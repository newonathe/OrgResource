"""Compare recorded actual JAR hashes to Maven Central bytes; inspect POM declarations only."""
import argparse
import concurrent.futures
import functools
import hashlib
import io
import json
import pathlib
import re
import urllib.request
import xml.etree.ElementTree as ET
import zipfile

HOST = "https://repo.maven.apache.org/maven2/"
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+-]{0,180}\Z")
HASH = re.compile(r"[a-f0-9]{64}\Z")
MAX_JAR = 128 * 1024 * 1024
MAX_POM = 2 * 1024 * 1024

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def url_for(gav, ext):
    require(len(gav)==3 and all(isinstance(x,str) and TOKEN.fullmatch(x) and ".." not in x for x in gav), "invalid_gav")
    g,a,v=gav
    require(all(TOKEN.fullmatch(x) for x in g.split(".")) and ext in ("jar","pom"), "invalid_path")
    return HOST+g.replace(".","/")+"/"+a+"/"+v+"/"+a+"-"+v+"."+ext

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def retrieve(url, limit):
    require(url.startswith(HOST),"invalid_host")
    op=urllib.request.build_opener(NoRedirect())
    req=urllib.request.Request(url,headers={"User-Agent":"OrgResource-public-dependency-evidence/1"})
    with op.open(req,timeout=15) as response:
        require(response.status==200 and response.geturl()==url,"unexpected_response")
        raw=response.read(limit+1)
    require(0<len(raw)<=limit,"response_size")
    return raw

def safe_text(x):
    if x is None or x.text is None:
        return ""
    s=" ".join(x.text.split())
    require(len(s)<=500 and all(ord(c)>=32 for c in s),"text_bound")
    return s

def parse_pom(raw):
    require(len(raw)<=MAX_POM and b"<!DOCTYPE" not in raw.upper() and b"<!ENTITY" not in raw.upper(),"unsafe_xml")
    root=ET.fromstring(raw)
    require(root.tag in ("project","{http://maven.apache.org/POM/4.0.0}project"),"pom_root")
    ns=root.tag.split("}")[0]+"}" if "}" in root.tag else ""
    def val(node,field):
        return safe_text(node.find(ns+field)) if node is not None else ""
    p=root.find(ns+"parent")
    parent=tuple(val(p,k) for k in ("groupId","artifactId","version")) if p is not None else None
    declared=tuple(val(root,k) for k in ("groupId","artifactId","version"))
    # Missing group/version may inherit literal parent fields; no general property interpolation.
    effective=(declared[0] or (parent[0] if parent else ""),declared[1],declared[2] or (parent[2] if parent else ""))
    licenses=[]
    for x in root.findall(ns+"licenses/"+ns+"license"):
        licenses.append({k:val(x,k) for k in ("name","url","distribution")})
    require(len(licenses)<=20,"license_count")
    return effective,parent,licenses

@functools.lru_cache(maxsize=512)
def pom(gav):
    url=url_for(gav,"pom")
    try:
        raw=retrieve(url,MAX_POM)
        effective,parent,licenses=parse_pom(raw)
        return {"gav":gav,"url":url,"sha256":digest(raw),"status":"PARSED",
                "identity":"MATCH" if effective==gav else "UNCONFIRMED",
                "declared_effective":effective,"parent":parent,"licenses":licenses}
    except (OSError,ValueError,ET.ParseError) as exc:
        return {"gav":gav,"url":url,"status":"UNAVAILABLE","error":type(exc).__name__}

def pom_chain(gav):
    chain=[]
    seen=set()
    for _ in range(8):
        if gav in seen:
            return chain,"PARENT_CYCLE"
        seen.add(gav)
        try:
            node=pom(gav)
        except ValueError:
            return chain,"PARENT_COORDINATE_UNRESOLVED"
        chain.append(node)
        if node["status"]!="PARSED":
            return chain,"POM_UNAVAILABLE"
        if node["identity"]!="MATCH":
            return chain,"POM_IDENTITY_UNCONFIRMED"
        if node["licenses"]:
            return chain,"DIRECT_DECLARATION" if len(chain)==1 else "ANCESTOR_DECLARATION"
        if node["parent"] is None:
            return chain,"NO_DECLARATION"
        gav=tuple(node["parent"])
    return chain,"PARENT_DEPTH_LIMIT"

def evaluate(row):
    gav=tuple(row["gav"])
    out=dict(row)
    url=url_for(gav,"jar")
    out["publisher_url"]=url
    if row["compare"]:
        try:
            raw=retrieve(url,MAX_JAR)
            require(zipfile.is_zipfile(io.BytesIO(raw)),"not_zip")
            h=digest(raw)
            out.update(publisher_sha256=h,binary_status="MATCH" if h==row["sha256"] else "MISMATCH")
        except (OSError,ValueError) as exc:
            out.update(binary_status="UNAVAILABLE",binary_error=type(exc).__name__)
    else:
        out["binary_status"]="PRIOR_MATCH_NOT_REPEATED"
    chain,status=pom_chain(gav)
    out.update(pom_chain=chain,pom_status=status,rights="BLOCKED")
    return out

def fixtures():
    raw=b'<project><groupId>g</groupId><artifactId>a</artifactId><version>1</version><licenses><license><name>Test</name></license></licenses></project>'
    require(parse_pom(raw)==(("g","a","1"),None,[{"name":"Test","url":"","distribution":""}]),"direct_fixture")
    raw=b'<project xmlns="http://maven.apache.org/POM/4.0.0"><parent><groupId>g</groupId><artifactId>p</artifactId><version>1</version></parent><artifactId>a</artifactId></project>'
    require(parse_pom(raw)==(("g","a","1"),("g","p","1"),[]),"parent_fixture")
    require(url_for(("g.x","a","1"),"pom")==HOST+"g/x/a/1/a-1.pom","url_fixture")
    for gav in [("g..x","a","1"),("g","../a","1"),("g","a","https://bad")]:
        try:
            url_for(gav,"jar")
        except ValueError:
            continue
        raise ValueError("unsafe_coordinate_accepted")
    for raw in [b'<!DOCTYPE project><project/>',b'<!ENTITY a "x"><project/>',b'<notproject/>']:
        try:
            parse_pom(raw)
        except (ValueError,ET.ParseError):
            continue
        raise ValueError("unsafe_pom_accepted")
    print('PUBLISHED_EVIDENCE_FIXTURES_OK {"cases":9}',flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--edition",choices=("A","C"),required=True)
    p.add_argument("--plan",type=pathlib.Path,required=True)
    a=p.parse_args()
    fixtures()
    require(a.plan.is_file() and not a.plan.is_symlink() and a.plan.stat().st_size<262144,"plan_path")
    rows=[json.loads(x) for x in a.plan.read_text(encoding="utf-8").splitlines()]
    require(len(rows)==223 and len({(r["edition"],r["name"]) for r in rows})==223,"plan_scope")
    for r in rows:
        require(r["edition"] in ("A","C") and HASH.fullmatch(r["sha256"]) and type(r["compare"]) is bool,"plan_row")
        url_for(r["gav"],"jar")
        require(r["name"]==r["gav"][1]+"-"+r["gav"][2]+".jar" and r["coordinate_basis"] in ("EMBEDDED_DIRECT","EXPLICIT_HYPOTHESIS"),"plan_coordinate")
    rows=[r for r in rows if r["edition"]==a.edition]
    require(len(rows)==(96 if a.edition=="A" else 127) and sum(r["compare"] for r in rows)==(87 if a.edition=="A" else 127),"edition_scope")
    counts={}
    pcounts={}
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        for result in pool.map(evaluate,rows):
            print("PUBLISHED_DEPENDENCY_EVIDENCE "+json.dumps(result,sort_keys=True,ensure_ascii=True),flush=True)
            k=result["binary_status"];counts[k]=counts.get(k,0)+1
            k=result["pom_status"];pcounts[k]=pcounts.get(k,0)+1
    if a.edition=="A":
        for gav in [("org.ow2.asm","asm-debug-all","6.0_ALPHA"),("org.ow2.asm","asm","7.0"),("org.ow2.asm","asm-commons","7.0"),("aopalliance","aopalliance","1.0")]:
            chain,status=pom_chain(gav)
            print("EMBEDDED_ORIGIN_POM "+json.dumps({"gav":gav,"chain":chain,"status":status,"rights":"BLOCKED"},sort_keys=True,ensure_ascii=True),flush=True)
    print("PUBLISHED_EVIDENCE_COMPLETE "+json.dumps({"edition":a.edition,"rows":len(rows),"binary":counts,"pom":pcounts,"rights":"BLOCKED"},sort_keys=True),flush=True)

if __name__=="__main__":
    main()
