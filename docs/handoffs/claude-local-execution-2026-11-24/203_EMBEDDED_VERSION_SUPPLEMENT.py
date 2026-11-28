"""Narrow exact publisher and embedded-source scope check; no application execution."""
import collections, hashlib, io, json, re, stat, struct, urllib.request, urllib.error, zipfile, sys
from pathlib import PurePosixPath
BASE="https://repo.maven.apache.org/maven2/"
ROWS=json.loads("[{\"edition\":\"A\",\"name\":\"aopalliance-repackaged-2.5.0-b42.jar\",\"sha256\":\"669869a9d7e98fcea34580de250db54531550487d03571f26b9592e712897423\",\"gav\":[\"org.glassfish.hk2.external\",\"aopalliance-repackaged\",\"2.5.0-b42\"]},{\"edition\":\"A\",\"name\":\"asm-all-repackaged-2.5.0-b42.jar\",\"sha256\":\"43387bb2613f2512f2ad5ca50c511bdbc0492db5344fa51805a1d53f7d50ae92\",\"gav\":[\"org.glassfish.hk2.external\",\"asm-all-repackaged\",\"2.5.0-b42\"]},{\"edition\":\"A\",\"name\":\"aspectjweaver-1.9.2.jar\",\"sha256\":\"b98ad94989052b195150edf1f85db2ee10f33e140d416f19f03c9746da16b691\",\"gav\":[\"org.aspectj\",\"aspectjweaver\",\"1.9.2\"]},{\"edition\":\"A\",\"name\":\"byte-buddy-1.9.3.jar\",\"sha256\":\"a27350be602caea67a33d31281496c84c69b5ab34ddc228e9ff2253fc8f9cd31\",\"gav\":[\"net.bytebuddy\",\"byte-buddy\",\"1.9.3\"]},{\"edition\":\"A\",\"name\":\"jersey-bean-validation-2.26.jar\",\"sha256\":\"e2ff78d81dd2322263af92ca456a788738d4521de36f60373a6459b75488538f\",\"gav\":[\"org.glassfish.jersey.ext\",\"jersey-bean-validation\",\"2.26\"]},{\"edition\":\"A\",\"name\":\"jersey-common-2.26.jar\",\"sha256\":\"bc0e95153bef81c44439d25a662168226b9adee94db27c1198f9777e382b1b17\",\"gav\":[\"org.glassfish.jersey.core\",\"jersey-common\",\"2.26\"]},{\"edition\":\"A\",\"name\":\"jersey-media-json-jackson-2.26.jar\",\"sha256\":\"30be0064c3675baa483daead2cf45ba35535bb29acae904a318fcb454cf507d0\",\"gav\":[\"org.glassfish.jersey.media\",\"jersey-media-json-jackson\",\"2.26\"]},{\"edition\":\"A\",\"name\":\"jersey-server-2.26.jar\",\"sha256\":\"d9f7a1e0d39267eb02c87046d205f2a90e38f2d2a3be885a619263f732a47935\",\"gav\":[\"org.glassfish.jersey.core\",\"jersey-server\",\"2.26\"]},{\"edition\":\"A\",\"name\":\"snakeyaml-1.23.jar\",\"sha256\":\"13009fb5ede3cf2be5a8d0f1602155aeaa0ce5ef5f9366892bd258d8d3d4d2b1\",\"gav\":[\"org.yaml\",\"snakeyaml\",\"1.23\"]},{\"edition\":\"A\",\"name\":\"spring-aop-5.1.2.RELEASE.jar\",\"sha256\":\"46ab5d470272b8c3b06714ca27709f9fabdc65ada5ffa4b0744042dbc85c4466\",\"gav\":[\"org.springframework\",\"spring-aop\",\"5.1.2.RELEASE\"]},{\"edition\":\"C\",\"name\":\"aopalliance-repackaged-4.0.3.jar\",\"sha256\":\"aeb7d67b20730a1533448083dd5d6d6c837e577b10ccf1e534cf0951bc573470\",\"gav\":[\"org.glassfish.hk2.external\",\"aopalliance-repackaged\",\"4.0.3\"]},{\"edition\":\"C\",\"name\":\"aspectjweaver-1.9.25.1.jar\",\"sha256\":\"4fe86fdc18faea571f29129c70eaad5d121363504a06d7907be88f6c60ba3116\",\"gav\":[\"org.aspectj\",\"aspectjweaver\",\"1.9.25.1\"]},{\"edition\":\"C\",\"name\":\"byte-buddy-1.18.15.jar\",\"sha256\":\"e64ed8697df67cbce8158a6e926cbe841f97d01719d719b7b84784826a9b2b27\",\"gav\":[\"net.bytebuddy\",\"byte-buddy\",\"1.18.15\"]},{\"edition\":\"C\",\"name\":\"jersey-bean-validation-4.0.3.jar\",\"sha256\":\"8f154b37c204c50c6a108bb29985292d5b6072e84e242046f50e6b42ad7d3681\",\"gav\":[\"org.glassfish.jersey.ext\",\"jersey-bean-validation\",\"4.0.3\"]},{\"edition\":\"C\",\"name\":\"jersey-common-4.0.3.jar\",\"sha256\":\"6480837fa63edd71141aa35e4d8d8d15ccd49234246ce0d3ef3eedb9e8cb1c03\",\"gav\":[\"org.glassfish.jersey.core\",\"jersey-common\",\"4.0.3\"]},{\"edition\":\"C\",\"name\":\"jersey-media-json-jackson-4.0.3.jar\",\"sha256\":\"cd84f283624bfaf35e354353162d5c701a297fb59aa78e5e2b347dfd09c20860\",\"gav\":[\"org.glassfish.jersey.media\",\"jersey-media-json-jackson\",\"4.0.3\"]},{\"edition\":\"C\",\"name\":\"jersey-server-4.0.3.jar\",\"sha256\":\"7e62e6a96a4aedc7e9905b8e429d4768b9b3ac449e6a35ac9b8c5b1004364437\",\"gav\":[\"org.glassfish.jersey.core\",\"jersey-server\",\"4.0.3\"]},{\"edition\":\"C\",\"name\":\"snakeyaml-2.6.jar\",\"sha256\":\"c8f7a98e7394adda02f6317249710e4d1b4c7a25aa8c7eace0c2eea52eb8bf85\",\"gav\":[\"org.yaml\",\"snakeyaml\",\"2.6\"]},{\"edition\":\"C\",\"name\":\"spring-aop-7.0.10.jar\",\"sha256\":\"babf50a645f4f788e1267078cf891e472f657cabf65518055cf5214220574e3f\",\"gav\":[\"org.springframework\",\"spring-aop\",\"7.0.10\"]}]")
ORIGINS={
 "guava18":("com.google.guava","guava","18.0"),
 "guava33.3":("com.google.guava","guava","33.3.0-jre"),
 "guava33.7":("com.google.guava","guava","33.7.2-jre"),
 "asm5.1":("org.ow2.asm","asm-debug-all","5.1"),
 "asm6alpha":("org.ow2.asm","asm-debug-all","6.0_ALPHA"),
 "asm7":("org.ow2.asm","asm","7.0"),
 "asm9.10.1":("org.ow2.asm","asm","9.10.1"),
 "aop1":("aopalliance","aopalliance","1.0")}
def url(gav,suffix):
    g,a,v=gav
    return BASE+g.replace(".","/")+"/"+a+"/"+v+"/"+a+"-"+v+suffix
ALLOWED={url(x["gav"],s) for x in ROWS for s in (".jar","-sources.jar",".pom")}|{url(g,s) for g in ORIGINS.values() for s in (".jar","-sources.jar")}
def req(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest()
def emit(tag,**kw): print(tag+":"+json.dumps(kw,sort_keys=True),flush=True)
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw): return None
def fetch(u,limit=16*1024*1024):
    req(u in ALLOWED,"URL not allowlisted")
    op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    with op.open(urllib.request.Request(u,headers={"User-Agent":"OrgResource-embedded-provenance"}),timeout=25) as r:
        req(r.status==200 and r.geturl()==u,"response")
        b=r.read(limit+1)
    req(len(b)<=limit,"download bound");return b
def safe(n):
    return not n.startswith("/") and "\\" not in n and ".." not in PurePosixPath(n).parts and not any(ord(c)<32 for c in n)
def members(b):
    out={};seen=set()
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        infos=z.infolist();req(len(infos)<=30000 and sum(x.file_size for x in infos)<=120*1024*1024,"expanded bound")
        for x in infos:
            req(safe(x.filename) and x.filename not in seen,"path/duplicate")
            seen.add(x.filename)
            if x.is_dir():continue
            req(stat.S_IFMT(x.external_attr>>16) in (0,stat.S_IFREG) and not x.flag_bits&1,"file type")
            if x.filename.endswith((".class",".java",".pom","pom.xml","pom.properties")) or re.search(r"(^|/)(manifest.mf|license[^/]*|notice[^/]*|copying[^/]*)$",x.filename,re.I):
                req(x.file_size<=3*1024*1024,"member bound")
                out[x.filename]=z.read(x)
    return out
def optional(g,s):
    try:
        b=fetch(url(g,s));return b,members(b) if s.endswith(".jar") else {}
    except urllib.error.HTTPError as e:
        emit("ORIGIN_UNAVAILABLE",gav=g,suffix=s,http=e.code);return None,{}
def class_scope(f,p):
    return {n:b for n,b in f.items() if n.startswith(p) and n.endswith(".class")}
def roots(f):
    return sorted({n[:-6].split("$",1)[0] for n in f})
def normalize_cp(b,old,new):
    # Exact byte comparison after replacing UTF8 CP strings only. No instruction normalization.
    req(b[:4]==b"\xca\xfe\xba\xbe","class magic")
    count=int.from_bytes(b[8:10],"big"); pos=10;out=bytearray(b[:10]);i=1
    while i<count:
        tag=b[pos];pos+=1;out.append(tag)
        if tag==1:
            n=int.from_bytes(b[pos:pos+2],"big");pos+=2;v=b[pos:pos+n];pos+=n
            req(len(v)==n,"truncated utf8")
            v=v.replace(old.encode(),new.encode()).replace(old.replace("/",".").encode(),new.replace("/",".").encode())
            req(len(v)<65536,"utf8 bound");out.extend(struct.pack(">H",len(v)));out.extend(v)
        else:
            size={3:4,4:4,5:8,6:8,7:2,8:2,9:4,10:4,11:4,12:4,15:3,16:2,17:4,18:4,19:2,20:2}.get(tag)
            req(size is not None and pos+size<=len(b),"invalid cp")
            out.extend(b[pos:pos+size]);pos+=size
            if tag in (5,6):i+=1
        i+=1
    out.extend(b[pos:]);return bytes(out)
def source_lines(b):
    # Deliberately only line-set similarity, not an equivalence oracle.
    return {re.sub(r"\s+","",s) for s in b.decode("utf-8",errors="replace").splitlines() if s.strip() and not s.lstrip().startswith(("//","*","/*","package ","import "))}
def compare_origin(scope,prefix,label,origprefix,cache):
    f=cache[label];o=class_scope(f,origprefix);overlap=0;raw=0;normalized=0
    for name,b in scope.items():
        n=origprefix+name[len(prefix):]
        if n not in o:continue
        overlap+=1;raw+=b==o[n];normalized+=normalize_cp(o[n],origprefix.rstrip("/"),prefix.rstrip("/"))==b
    emit("CLASS_ORIGIN_COMPARISON",origin=label,scope=len(scope),origin_scope=len(o),name_overlap=overlap,raw_equal=raw,relocation_only_equal=normalized,negative_not_disproof_of_origin=True)
def check(row,cache):
    g=row["gav"]; label=row["edition"]+":"+row["name"]
    b=fetch(url(g,".jar"));req(sha(b)==row["sha256"],"exact binary pin mismatch "+label);f=members(b)
    src,s=optional(g,"-sources.jar")
    emit("ARTIFACT",id=label,sha256=sha(b),source_sha256=sha(src) if src else None,java_files=sum(n.endswith(".java") for n in s),classes=sum(n.endswith(".class") for n in f))
    a=g[1]
    prefixes=[]
    if a=="jersey-common": prefixes=["org/glassfish/jersey/internal/guava/","org/glassfish/jersey/internal/jsr166/"]
    if a=="jersey-server": prefixes=["jersey/repackaged/org/objectweb/asm/","org/glassfish/jersey/server/internal/monitoring/core/"]
    if a=="jersey-bean-validation": prefixes=[n.rsplit("/",1)[0]+"/" for n in f if n.endswith(".class") and "repackaged" in n]
    if a=="jersey-media-json-jackson":prefixes=[n.rsplit("/",1)[0]+"/" for n in f if n.endswith(".class") and ("repackaged" in n or "/jackson/jaxrs/" in n)]
    if a=="asm-all-repackaged":prefixes=["org/glassfish/hk2/external/org/objectweb/asm/"]
    if a=="byte-buddy":prefixes=["net/bytebuddy/jar/asm/"]
    if a=="aspectjweaver":prefixes=["org/aspectj/apache/bcel/","org/aspectj/asm/","aj/org/objectweb/asm/","org/aspectj/weaver/asm/"]
    if a=="aopalliance-repackaged" or a=="spring-aop":prefixes=["org/aopalliance/"]
    if a=="snakeyaml":prefixes=["org/yaml/snakeyaml/external/"]
    for prefix in sorted(set(prefixes)):
        scope=class_scope(f,prefix); rr=roots(scope);missing=[n for n in rr if n+".java" not in s]
        emit("EMBEDDED_SCOPE",id=label,prefix=prefix,classes=len(scope),roots=len(rr),matched_source_paths=len(rr)-len(missing) if src else None,unmatched_roots=missing[:100],unmatched_count=len(missing))
        if not scope:continue
        if a=="jersey-common" and "guava" in prefix:
            for origin in ("guava18","guava33.3","guava33.7"):
                os=cache[origin]; byname=collections.defaultdict(list)
                for n,v in os.items():
                    if n.startswith("com/google/common/") and n.endswith(".java"):byname[n.rsplit("/",1)[-1]].append(v)
                scores=[]
                for n in rr:
                    if n+".java" not in s:continue
                    left=source_lines(s[n+".java"])
                    cand=byname[n.rsplit("/",1)[-1]+".java"]
                    if not cand or not left:continue
                    score=max(len(left & source_lines(v))/max(1,len(left | source_lines(v))) for v in cand)
                    scores.append(score)
                emit("GUAVA_SOURCE_SCREEN",id=label,origin=origin,matched_names=len(scores),mean_line_jaccard=round(sum(scores)/len(scores),5) if scores else None,at_least_half=sum(v>=0.5 for v in scores),not_equivalence=True)
        if a=="asm-all-repackaged":
            for o in ("asm5.1","asm6alpha"):compare_origin(scope,prefix,o,"org/objectweb/asm/",cache)
        if a=="byte-buddy":
            for o in ("asm7","asm9.10.1"):compare_origin(scope,prefix,o,"org/objectweb/asm/",cache)
        if a=="jersey-server" and "objectweb" in prefix:compare_origin(scope,prefix,"asm9.10.1","org/objectweb/asm/",cache)
        if "aopalliance" in prefix:compare_origin(scope,prefix,"aop1","org/aopalliance/",cache)
        if a=="snakeyaml":
            for n in rr:
                v=s.get(n+".java")
                if v is not None:
                    text=v[:16000].decode("utf-8",errors="replace").lower()
                    emit("SNAKEYAML_EXTERNAL_SOURCE",id=label,path=n+".java",sha256=sha(v),apache="apache license" in text,bsd="redistribution and use" in text,public_domain="public domain" in text,mit="permission is hereby granted" in text,copyright="copyright" in text)
    for n,v in f.items():
        if re.search(r"(^|/)(license[^/]*|notice[^/]*|copying[^/]*)$",n,re.I):emit("NOTICE_MEMBER",id=label,path=n,length=len(v),sha256=sha(v))
    emit("ARTIFACT_END",id=label,rights="BLOCKED")

# Supplement only the version-specific origin comparisons not performed in first job.
EXTRA={"asm7commons":("org.ow2.asm","asm-commons","7.0"),"asm9.11":("org.ow2.asm","asm","9.11"),"asm9.11commons":("org.ow2.asm","asm-commons","9.11"),"asm9.9":("org.ow2.asm","asm","9.9"),"asm9.9commons":("org.ow2.asm","asm-commons","9.9")}
ALLOWED.update(url(g,".jar") for g in EXTRA.values())
ASPECTJ_BETA="https://raw.githubusercontent.com/eclipse-aspectj/aspectj/49ea3fa06fe01630938ccff53bfd2f83ea3d60c6/lib/asm/asm-7.0-beta.renamed.jar"
ALLOWED.add(ASPECTJ_BETA)
def supplement():
    # Exact class CP UTF8 replacement control; preserves all other bytes and detects a changed byte.
    b=b"\xca\xfe\xba\xbe\x00\x00\x00\x34\x00\x02\x01\x00\x03a/b"+b"\x00\x01"
    expected=b"\xca\xfe\xba\xbe\x00\x00\x00\x34\x00\x02\x01\x00\x03x/y"+b"\x00\x01"
    req(normalize_cp(b,"a/b","x/y")==expected,"relocation fixture")
    req(normalize_cp(b,"a/b","x/y")!=expected[:-1]+b"\x02","changed-byte refusal fixture")
    emit("SUPPLEMENT_CONTROLS",passed=2)
    cache={}
    for name,gav in EXTRA.items():
        data,f=optional(gav,".jar");req(data is not None,"exact origin absent "+name)
        cache[name]=f
        emit("ORIGIN",origin=name,gav=gav,sha256=sha(data),members=len(f))
    beta=fetch(ASPECTJ_BETA); cache["aspectjA_beta"]=members(beta)
    emit("ORIGIN",origin="aspectjA_beta",url=ASPECTJ_BETA,sha256=sha(beta),members=len(cache["aspectjA_beta"]))
    for row in ROWS:
        a=row["gav"][1];ed=row["edition"]
        if a not in ("byte-buddy","aspectjweaver"):continue
        b=fetch(url(row["gav"],".jar"));req(sha(b)==row["sha256"],"pin mismatch"); f=members(b)
        pre="net/bytebuddy/jar/asm/" if a=="byte-buddy" else "aj/org/objectweb/asm/"
        scope=class_scope(f,pre)
        emit("SUPPLEMENT_ARTIFACT",id=ed+":"+row["name"],prefix=pre,count=len(scope))
        if a=="byte-buddy" and ed=="A":
            compare_origin(scope,pre,"asm7commons","org/objectweb/asm/",cache)
        elif a=="byte-buddy":
            compare_origin(scope,pre,"asm9.11","org/objectweb/asm/",cache)
            compare_origin(scope,pre,"asm9.11commons","org/objectweb/asm/",cache)
        elif ed=="A":
            compare_origin(scope,pre,"aspectjA_beta",pre,cache)
        else:
            compare_origin(scope,pre,"asm9.9","org/objectweb/asm/",cache)
            compare_origin(scope,pre,"asm9.9commons","org/objectweb/asm/",cache)
    emit("SUPPLEMENT_END",rights="BLOCKED")
if __name__=="__main__":supplement()
