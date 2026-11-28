"""L04 narrow historical license provenance; no code execution/extraction or license election."""
import gzip, hashlib, io, json, re, stat, tarfile, urllib.request, zipfile
from pathlib import PurePosixPath
BASE="https://repo.maven.apache.org/maven2/"
ARTIFACTS={
 "dom4j":("org/dom4j/dom4j/2.1.1/dom4j-2.1.1","a2ef5fb4990b914a31176c51f6137f6f04253dd165420985051f9fd4fb032128"),
 "antlr":("antlr/antlr/2.7.7/antlr-2.7.7","88fbda4b912596b9f56e8e12e580cc954bacfb51776ecfddd3e18fc1cf56dc4c"),
 "osgi":("org/glassfish/hk2/osgi-resource-locator/1.0.1/osgi-resource-locator-1.0.1","775003be577e8806f51b6e442be1033d83be2cb2207227b349be0bf16e6c0843")}
ANTLR_SOURCE="https://www.antlr2.org/download/antlr-2.7.7.tar.gz"
DOM_LICENSE="https://raw.githubusercontent.com/dom4j/dom4j/b408f43b5abc0b0f408819e620bd69e72248352f/LICENSE"
ALLOWED={BASE+stem+s for stem,_ in ARTIFACTS.values() for s in (".jar","-sources.jar")} | {ANTLR_SOURCE,DOM_LICENSE}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
def req(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def emit(label,**kw): print(label+":"+json.dumps(kw,sort_keys=True),flush=True)
def fetch(url,limit):
    req(url in ALLOWED,"unapproved URL")
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    with op.open(urllib.request.Request(url,headers={"User-Agent":"OrgResource-public-provenance-check"}),timeout=25) as r:
        req(r.status==200 and r.geturl()==url,"unexpected response")
        b=r.read(limit+1)
    req(len(b)<=limit,"oversize response")
    return b
def legal(name):
    return bool(re.search(r"(^|[./_-])(license|licence|notice|copying|copyright)([./_-]|$)",name,re.I))
def safe(name):
    return not name.startswith("/") and "\\" not in name and ".." not in PurePosixPath(name).parts and not any(ord(c)<32 for c in name)
def zipread(b, kind):
    out={}
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        seen=set(); infos=z.infolist()
        req(len(infos)<=10000 and sum(x.file_size for x in infos)<=80*1024*1024,"ZIP bounds")
        for x in infos:
            req(safe(x.filename) and x.filename not in seen,"unsafe or duplicate ZIP member")
            seen.add(x.filename)
            if x.is_dir(): continue
            req(stat.S_IFMT(x.external_attr>>16) in (0,stat.S_IFREG) and not x.flag_bits&1,"unsafe ZIP file type")
            if legal(x.filename) or x.filename.endswith(".java") or (kind=="binary" and x.filename.endswith(".class")):
                req(x.file_size<=2*1024*1024,"member bound")
                out[x.filename]=z.read(x)
    return out
def tarread(b):
    with gzip.GzipFile(fileobj=io.BytesIO(b)) as g: raw=g.read(80*1024*1024+1)
    req(len(raw)<=80*1024*1024,"expanded archive bound")
    out={}; seen=set()
    with tarfile.open(fileobj=io.BytesIO(raw),mode="r:") as t:
        for i,x in enumerate(t):
            req(i<10000 and safe(x.name) and x.name not in seen,"unsafe or duplicate TAR member")
            seen.add(x.name)
            if x.isdir(): continue
            req(x.isfile(),"nonregular TAR member")
            if legal(x.name) or x.name.endswith(".java"):
                req(x.size<=2*1024*1024,"member bound")
                out[x.name]=t.extractfile(x).read()
    return out
def marks(b):
    t=b.decode("utf-8",errors="replace").lower()
    return {k:s in t for k,s in {"cddl":"common development and distribution license","cddl_1_0":"version 1.0","cddl_1_1":"version 1.1","cpe":"classpath","public_domain":"public domain","bsd":"redistribution and use","due_credit":"due credit","gpl":"general public license"}.items()}
def notice_inventory(label,files):
    for n,b in sorted(files.items()):
        if legal(n): emit("LEGAL_MEMBER",artifact=label,path=n,length=len(b),sha256=sha(b),markers=marks(b))
def compare(name):
    stem,pin=ARTIFACTS[name]
    binary=fetch(BASE+stem+".jar",8*1024*1024)
    req(sha(binary)==pin,"binary pin mismatch")
    files=zipread(binary,"binary"); classes=[x for x in files if x.endswith(".class")]
    req(bool(classes),"no classes")
    emit("BINARY_PIN",artifact=name,sha256=pin,classes=len(classes),legal_members=sum(legal(x) for x in files))
    notice_inventory(name+":binary",files)
    if name=="antlr":
        emit("ANTLR_BINARY_SCOPE",python_generator=sum(x.startswith("antlr/actions/python/") for x in classes),python_runtime=sum(x.startswith("lib/python/") for x in classes))
        source=fetch(ANTLR_SOURCE,12*1024*1024)
        req(hashlib.md5(source,usedforsecurity=False).hexdigest()=="01cc9a2a454dd33dcd8c856ec89af090","historical MD5 cross-check differs")
        src=tarread(source); url=ANTLR_SOURCE
    else:
        url=BASE+stem+"-sources.jar"; source=fetch(url,12*1024*1024); src=zipread(source,"source")
    emit("SOURCE_RECEIPT",artifact=name,url=url,sha256=sha(source),java_files=sum(x.endswith(".java") for x in src),legal_members=sum(legal(x) for x in src))
    notice_inventory(name+":source",src)
    java=[x for x in src if x.endswith(".java")]
    roots={x.split("$")[0].removesuffix(".class") if "$" not in x else x.split("$")[0] for x in classes}
    unmatched=[x for x in sorted(roots) if not any(y==x+".java" or y.endswith("/"+x+".java") for y in java)]
    emit("CLASS_SOURCE_PATH_SCOPE",artifact=name,roots=len(roots),unmatched=unmatched[:40],unmatched_count=len(unmatched),bytecode_equivalence=False)
    if name=="osgi":
        for n in sorted(java):
            b=src[n][:16000]
            urls=sorted(set(re.findall(rb"https?://[A-Za-z0-9./_+%-]+CDDL[A-Za-z0-9./_+%-]*",b)))
            emit("OSGI_HEADER",path=n,sha256=sha(src[n]),markers=marks(b),license_urls=[u.decode("ascii") for u in urls])
    if name=="antlr":
        for n in sorted(java):
            if "/antlr/actions/python/" in "/"+n:
                emit("ANTLR_PYTHON_SOURCE",path=n,sha256=sha(src[n]),markers=marks(src[n][:16000]))
    if name=="dom4j":
        b=fetch(DOM_LICENSE,128*1024)
        emit("DOM4J_EXACT_TAG_LICENSE",length=len(b),sha256=sha(b),markers=marks(b),matching_source_license=[n for n,v in src.items() if legal(n) and v==b])
    emit("SCOPE_END",artifact=name,rights="BLOCKED",source_path_match_not_binary_equivalence=True)
if __name__=="__main__":
    import sys
    req(len(sys.argv)==2 and sys.argv[1] in ARTIFACTS,"unknown artifact")
    compare(sys.argv[1])
