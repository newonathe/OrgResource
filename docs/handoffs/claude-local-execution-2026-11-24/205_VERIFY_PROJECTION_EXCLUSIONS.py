"""L09 metadata-only fail-closed exclusion guard. No raw excluded file reads or distribution."""
import collections, copy, csv, hashlib, io, json, re
from pathlib import Path
ROOT=Path(__file__).parent
MANIFEST=ROOT/"189_PROFESSOR_SOFTWARE_PROJECTION_CANDIDATE.json"
INDEX=ROOT/"65_PR57_PRIVACY_REVIEW_INDEX.csv"
PINS={"A":"7f8c0746da18fd54b47f430ac1435ac36e605d67","C":"677e98f01e6d067350c1198790210925b2bb1e6f"}
COUNTS={("A","INCLUDE_CANDIDATE"):116,("A","EXCLUDE"):388,("C","INCLUDE_CANDIDATE"):175,("C","EXCLUDE"):785,("C","HOLD_OPERATOR"):2}
PREFIX={"A":"01 - Course Final A/","C":"02 - Extended C/"}
FLAGS={"REDACTION_RECOMMENDED","MINIMIZATION_RECOMMENDED"}
def req(ok,msg):
    if not ok:raise ValueError(msg)
def gitblob(b):
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def load():
    b=MANIFEST.read_bytes();i=INDEX.read_bytes()
    req(gitblob(b)=="12597ba5b6f6387d3edf015caae9ad550a27e245","manifest pin")
    req(gitblob(i)=="0e9cb1af2bb79cdd7c06a584c999c496fa2c34ec","privacy index pin")
    j=json.loads(b)
    req(j["schema"]=="orgresource-professor-projection-candidate-v1" and j["status"]=="SOURCE_METADATA_ONLY_NOT_RELEASE_AUTHORIZATION","authority")
    index=list(csv.DictReader(io.StringIO(i.decode("utf-8"))))
    req(len(index)==86 and len({x["path"] for x in index})==86,"index rows")
    f=[x for x in index if x["disposition"] in FLAGS]
    req(collections.Counter(x["disposition"] for x in f)=={"REDACTION_RECOMMENDED":8,"MINIMIZATION_RECOMMENDED":5},"flag counts")
    return j["rows"],{x["path"]:x["blob"] for x in f}
def key(path):
    req(isinstance(path,str) and path and path.isascii(),"unsafe path")
    parts=path.split("/")
    req(all(x and x not in (".","..") and not x.endswith((" ",".")) and not re.search(r'[<>:"\\|?*\x00-\x1f\x7f]',x) and x.casefold()!=".git" and not re.fullmatch(r"(?i)(CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])(?:\..*)?",x) for x in parts),"unsafe path")
    return path.casefold()
def identity(r):
    return tuple(r[k] for k in ("edition","ref","path","sha","mode","size","status","dest"))
def guard(rows,approved,flags):
    req(len(rows)==len(approved)==1466,"row count")
    expected={(r["edition"],r["path"]):identity(r) for r in approved}
    req(len(expected)==1466,"approved uniqueness")
    held={r["path"]:r["sha"] for r in approved if r["status"]=="HOLD_OPERATOR"}
    req(len(held)==2,"held count")
    denied_hash=set(flags.values())|set(held.values())
    denied_path={x.casefold() for x in flags}|{x.casefold() for x in held}
    seen=set();destinations=set();counts=collections.Counter()
    for r in rows:
        ed=r["edition"];path=r["path"];rid=(ed,path)
        req(ed in PINS and r["ref"]==PINS[ed],"edition/ref")
        req(rid not in seen,"duplicate source");seen.add(rid)
        status=r["status"];counts[ed,status]+=1
        if status=="INCLUDE_CANDIDATE":
            req(r["sha"] not in denied_hash and path.casefold() not in denied_path,"flagged or held inclusion")
            req(r["dest"]==PREFIX[ed]+path,"destination mismatch")
            k=key(r["dest"]);req(k not in destinations,"case alias");destinations.add(k)
            req(r["mode"] in ("100644","100755") and type(r["size"]) is int and 0<=r["size"]<=8*1024*1024 and re.fullmatch("[0-9a-f]{40}",r["sha"]),"invalid include")
        else:req(not r["dest"],"excluded destination")
        req(expected.get(rid)==identity(r),"exact disposition or identity drift")
    req(seen==set(expected) and counts==COUNTS,"coverage/counts")
    for k in destinations:
        parts=k.split("/")
        req(not any("/".join(parts[:n]) in destinations for n in range(1,len(parts))),"file prefix collision")
    source={(r["edition"],r["path"]):r for r in rows}
    for path,sha in flags.items():
        req(("A",path) not in source,"flag present in frozen A")
        r=source.get(("C",path));req(r and r["sha"]==sha and r["status"]=="EXCLUDE" and r["dest"]=="","flag not excluded")
    return {"rows":len(rows),"included":len(destinations),"excluded":1173,"held":2,"privacy_flags":13}
def refusal(approved,flags,label,mutate):
    trial=copy.deepcopy(approved);mutate(trial)
    try:guard(trial,approved,flags)
    except ValueError as exc: print("EXCLUSION_REFUSAL_OK:"+label+":"+str(exc))
    else:raise AssertionError("unexpected acceptance: "+label)
def main():
    approved,flags=load()
    print("EXCLUSION_GUARD_OK:"+json.dumps(guard(approved,approved,flags),sort_keys=True))
    incl=next(i for i,r in enumerate(approved) if r["edition"]=="C" and r["status"]=="INCLUDE_CANDIDATE")
    flag=next(i for i,r in enumerate(approved) if r["edition"]=="C" and r["path"] in flags)
    held=next(i for i,r in enumerate(approved) if r["status"]=="HOLD_OPERATOR")
    excluded=next(i for i,r in enumerate(approved) if r["edition"]=="C" and r["status"]=="EXCLUDE" and r["path"] not in flags)
    def promote(t,i):
        t[i]["status"]="INCLUDE_CANDIDATE";t[i]["dest"]=PREFIX["C"]+t[i]["path"]
    def swap(t,i):
        promote(t,i);t[incl]["status"]="EXCLUDE";t[incl]["dest"]=""
    tests=[
        ("flagged-same-count-swap",lambda t:swap(t,flag)),
        ("unapproved-same-count-swap",lambda t:swap(t,excluded)),
        ("operator-held",lambda t:promote(t,held)),
        ("flagged-blob-renamed",lambda t:t[incl].update(sha=approved[flag]["sha"])),
        ("held-blob-renamed",lambda t:t[incl].update(sha=approved[held]["sha"])),
        ("excluded-destination",lambda t:t[flag].update(dest="02 - Extended C/fictional.txt")),
        ("included-destination-alias",lambda t:t[incl].update(dest=t[incl]["dest"].upper())),
        ("changed-byte-identity",lambda t:t[incl].update(sha="0"*40)),
        ("changed-mode",lambda t:t[incl].update(mode="120000")),
        ("wrong-ref",lambda t:t[incl].update(ref=PINS["A"])),
        ("duplicate-row",lambda t:t.__setitem__(incl,copy.deepcopy(t[flag]))),
        ("removed-row",lambda t:t.pop(incl)),
    ]
    for label,fn in tests:refusal(approved,flags,label,fn)
    # These synthetic paths independently exercise the Windows-safe path helper.
    for s in ("../escape","C:/drive","a\\b","a/.git/config","a/CON.txt","a/x.","a/x "):
        try:key(s)
        except ValueError:print("EXCLUSION_PATH_REFUSAL_OK")
        else:raise AssertionError("unsafe path accepted")
    req(guard(approved,approved,flags)["included"]==291,"positive recheck")
    print("EXCLUSION_END:12 mutation refusals;7 path refusals;metadata only;no distribution")
if __name__=="__main__":main()
