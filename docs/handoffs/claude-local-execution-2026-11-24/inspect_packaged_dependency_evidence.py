"""Read-only dependency evidence from bound Spring Boot JARs. No application execution."""
import argparse
import hashlib
import io
import json
import pathlib
import re
import stat
import urllib.error
import urllib.request
import zipfile

OUTER = "37db61e0ff82954d88a7158f7f92b12f6a5dfd4f3c84dac5e900bc59ca6dffc9"
INNER = "773f3418d72ad066ace066c35bc359a4eeec1ec18c4b9a73d8b3adcdc8889d3e"
MAX_JAR = 128 * 1024 * 1024
MAX_MEMBER = 4 * 1024 * 1024
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+-]{0,180}\Z")
JAR_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+-]{0,220}\.jar\Z")
SAFE_PATH = re.compile(r"[A-Za-z0-9_.$+@()/ -][A-Za-z0-9_.$+@()/ -]{0,300}\Z")
PRIORITY = {
    "osgi-resource-locator-1.0.1.jar": ("org.glassfish.hk2", "osgi-resource-locator", "1.0.1"),
    "asm-all-repackaged-2.5.0-b42.jar": ("org.glassfish.hk2.external", "asm-all-repackaged", "2.5.0-b42"),
    "aopalliance-repackaged-2.5.0-b42.jar": ("org.glassfish.hk2.external", "aopalliance-repackaged", "2.5.0-b42"),
    "byte-buddy-1.9.3.jar": ("net.bytebuddy", "byte-buddy", "1.9.3"),
    "antlr-2.7.7.jar": ("antlr", "antlr", "2.7.7"),
    "dom4j-2.1.1.jar": ("org.dom4j", "dom4j", "2.1.1"),
    "snakeyaml-1.23.jar": ("org.yaml", "snakeyaml", "1.23"),
    "aspectjweaver-1.9.2.jar": ("org.aspectj", "aspectjweaver", "1.9.2"),
    "javax.inject-1.jar": ("javax.inject", "javax.inject", "1"),
}

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def emit(marker, **data):
    print(marker + " " + json.dumps(data, sort_keys=True, ensure_ascii=True), flush=True)

def member_type_ok(entry):
    return stat.S_IFMT(entry.external_attr >> 16) in (0, stat.S_IFREG, stat.S_IFDIR)

def member_type_record(entry):
    # Raw central-directory flags; never interpret a nested payload as a filesystem link.
    return {"path": entry.filename if SAFE_PATH.fullmatch(entry.filename) else None,
            "path_sha256": digest(entry.filename.encode("utf-8")),
            "create_system": entry.create_system, "external_attr": entry.external_attr,
            "unix_type_bits": stat.S_IFMT(entry.external_attr >> 16)}

def checked_members(z, bound, nested_read_only=False):
    entries = z.infolist()
    require(0 < len(entries) <= 100000, "member_count")
    require(len({x.filename for x in entries}) == len(entries), "duplicate_member")
    require(sum(x.file_size for x in entries) <= bound, "expansion_bound")
    for x in entries:
        n = x.filename
        require(not n.startswith("/") and "\\" not in n and ":" not in n
                and ".." not in n.split("/") and not any(ord(c) < 32 for c in n), "unsafe_member")
        if not nested_read_only:
            require(member_type_ok(x), "member_type")
    return entries

def bounded_read(z, entry, limit=MAX_MEMBER):
    require(entry.file_size <= limit, "member_size")
    raw = z.read(entry)
    require(len(raw) == entry.file_size, "member_length")
    return raw

def kind(name):
    n = name.lower()
    if "/" in n and not n.startswith("meta-inf/"):
        return None
    tail = n.rsplit("/", 1)[-1]
    if re.fullmatch(r"(?:license|licence|copying)(?:[-_.][a-z0-9._-]+)?", tail) or n.startswith(("meta-inf/licenses/", "meta-inf/licences/")):
        return "license_candidate"
    if re.fullmatch(r"(?:notice|copyright|dependencies|third[-_]party)(?:[-_.][a-z0-9._-]+)?", tail):
        return "notice_candidate"
    if n.startswith("meta-inf/maven/") and tail in ("pom.xml", "pom.properties"):
        return tail
    if n == "meta-inf/manifest.mf":
        return "manifest"
    return None

def coordinate(name, raw):
    # Accept only literal, complete properties matching their Maven directory.
    if len(raw) > 16384:
        return None
    props = {}
    for line in raw.decode("latin-1").splitlines():
        m = re.fullmatch(r"(groupId|artifactId|version)\s*=\s*([A-Za-z0-9][A-Za-z0-9._+-]{0,180})", line.strip())
        if m:
            if m[1] in props:
                return None
            props[m[1]] = m[2]
    if set(props) != {"groupId", "artifactId", "version"}:
        return None
    g, a, v = (props[k] for k in ("groupId", "artifactId", "version"))
    if name != "META-INF/maven/" + g + "/" + a + "/pom.properties":
        return None
    return (g, a, v)

def url_for(gav, name):
    require(len(gav) == 3 and all(TOKEN.fullmatch(x) and ".." not in x for x in gav), "invalid_coordinate")
    g, a, v = gav
    require(all(TOKEN.fullmatch(x) for x in g.split(".")), "invalid_group")
    require(name == a + "-" + v + ".jar", "coordinate_filename_mismatch")
    return "https://repo.maven.apache.org/maven2/" + g.replace(".", "/") + "/" + a + "/" + v + "/" + name

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def publisher(name, gav, actual):
    url = url_for(gav, name)
    try:
        opener = urllib.request.build_opener(NoRedirect())
        with opener.open(urllib.request.Request(url, headers={"User-Agent":"OrgResource-read-only-audit/1"}), timeout=15) as response:
            require(response.status == 200 and response.geturl() == url, "unexpected_http")
            raw = response.read(MAX_JAR + 1)
            require(0 < len(raw) <= MAX_JAR, "publisher_size")
        require(zipfile.is_zipfile(io.BytesIO(raw)), "publisher_not_zip")
        h = digest(raw)
        emit("PUBLISHER_COMPARE", name=name, gav=gav, source=url, actual_sha256=actual,
             publisher_sha256=h, status="MATCH" if h == actual else "MISMATCH")
    except (OSError, ValueError, urllib.error.URLError) as exc:
        emit("PUBLISHER_COMPARE", name=name, gav=gav, source=url, actual_sha256=actual,
             status="UNAVAILABLE", error=type(exc).__name__)

def inspect_library(name, raw, edition):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        members = checked_members(z, 256 * 1024 * 1024, nested_read_only=True)
        anomalous = [x for x in members if not member_type_ok(x)]
        require(len(anomalous) <= 200, "nested_member_type_count")
        candidates = [x for x in members if not x.is_dir() and kind(x.filename)]
        require(len(candidates) <= 200 and sum(x.file_size for x in candidates) <= 8 * 1024 * 1024, "metadata_bound")
        gavs = set()
        records = []
        for x in sorted(candidates, key=lambda i:i.filename):
            k = kind(x.filename)
            if not member_type_ok(x):
                # Do not read or interpret an anomalous metadata entry. Keep explicit refusal.
                records.append({"kind":k, "status":"REFUSED_NONSTANDARD_MEMBER_TYPE",
                                "bytes":x.file_size, **member_type_record(x)})
                continue
            data = bounded_read(z, x)
            # Emit metadata hashes and safe filenames only; never raw license/POM/manifest text.
            require(SAFE_PATH.fullmatch(x.filename), "metadata_path")
            records.append({"path":x.filename,"kind":k,"bytes":len(data),"sha256":digest(data),"nonempty":bool(data.strip())})
            if k == "pom.properties":
                c = coordinate(x.filename, data)
                if c:
                    gavs.add(c)
        prefixes = ("org/objectweb/asm/", "net/bytebuddy/jar/asm/", "org/aspectj/apache/bcel/", "org/aspectj/asm/",
                    "org/aopalliance/", "javax/inject/", "org/yaml/snakeyaml/external/", "antlr/")
        counts = {p:sum(member_type_ok(x) and x.filename.startswith(p) and x.filename.endswith(".class") for x in members) for p in prefixes}
        direct = sorted(c for c in gavs if name == c[1] + "-" + c[2] + ".jar")
        emit("LIBRARY_EVIDENCE", edition=edition, name=name, sha256=digest(raw), bytes=len(raw),
             metadata=records, embedded_coordinates=sorted(gavs), direct_coordinate=direct,
             selected_class_prefix_counts={p:n for p,n in counts.items() if n},
             nested_member_type_anomalies=[member_type_record(x) for x in anomalous],
             metadata_refusals=sum(x.get("status")=="REFUSED_NONSTANDARD_MEMBER_TYPE" for x in records))
        return direct

def inspect_jar(raw, edition, compare):
    require(0 < len(raw) <= MAX_JAR, "jar_size")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries = checked_members(z, 512 * 1024 * 1024)
        libs = [x for x in entries if x.filename.startswith("BOOT-INF/lib/") and not x.is_dir()]
        require(0 < len(libs) <= 300 and sum(x.file_size for x in libs) <= MAX_JAR, "library_bound")
        if edition == "A":
            require(len(libs) == 96 and digest(raw) == INNER, "course_a_identity")
        names = set()
        for x in sorted(libs, key=lambda i:i.filename):
            name = x.filename.removeprefix("BOOT-INF/lib/")
            require(JAR_NAME.fullmatch(name) and name not in names, "library_name")
            names.add(name)
            data = bounded_read(z, x, MAX_JAR)
            direct = inspect_library(name, data, edition)
            if compare and name in PRIORITY:
                gav = PRIORITY[name]
                if direct and direct != [gav]:
                    emit("PUBLISHER_COMPARE", name=name, status="COORDINATE_CONFLICT", embedded=direct, expected=gav)
                else:
                    publisher(name, gav, digest(data))
        if compare:
            require(set(PRIORITY) <= names, "priority_inventory_missing")
        emit("PACKAGE_DEPENDENCY_EVIDENCE_OK", edition=edition, jar_sha256=digest(raw), libraries=len(libs),
             publisher_attempt_scope=len(PRIORITY) if compare else 0, runtime="NOT_RUN", rights="BLOCKED")

def fixtures():
    require(kind("META-INF/LICENSE.txt") == "license_candidate" and kind("META-INF/NOTICE") == "notice_candidate"
            and kind("foo/LICENSE") is None and kind("META-INF/maven/g/a/pom.properties") == "pom.properties", "kind_fixture")
    valid = b"groupId=g\nartifactId=a\nversion=1\n"
    require(coordinate("META-INF/maven/g/a/pom.properties",valid) == ("g","a","1"), "coordinate_fixture")
    require(coordinate("META-INF/maven/x/a/pom.properties",valid) is None, "path_fixture")
    require(coordinate("META-INF/maven/g/a/pom.properties",valid+b"version=2\n") is None, "duplicate_property_fixture")
    require(url_for(("g","a","1"),"a-1.jar").endswith("/g/a/1/a-1.jar"), "url_fixture")
    for gav,name in [(("g","a","1"),"b-1.jar"),(("g..x","a","1"),"a-1.jar"),(("g","../a","1"),"a-1.jar")]:
        try:
            url_for(gav,name)
        except ValueError:
            continue
        raise ValueError("invalid_url_accepted")
    for name in ("../escape", "/absolute", "bad\\path"):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:
            z.writestr(name,b"x")
        with zipfile.ZipFile(buf) as z:
            try:
                checked_members(z,100)
            except ValueError:
                continue
            raise ValueError("unsafe_zip_accepted")
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w") as z:
        link=zipfile.ZipInfo("META-INF/LICENSE")
        link.create_system=3
        link.external_attr=(stat.S_IFLNK | 0o777) << 16
        z.writestr(link,b"not-a-real-target")
    with zipfile.ZipFile(buf) as z:
        try:
            checked_members(z,100)
        except ValueError as e:
            require(str(e)=="member_type","wrong_type_refusal")
        else:
            raise ValueError("outer_link_accepted")
        entries=checked_members(z,100,nested_read_only=True)
        require(len(entries)==1 and not member_type_ok(entries[0]),"nested_type_not_retained")
        require(member_type_record(entries[0])["unix_type_bits"]==stat.S_IFLNK,"nested_type_not_recorded")
    emit("DEPENDENCY_EVIDENCE_FIXTURES_OK", cases=14, network="NOT_RUN")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--edition", choices=("A","C"),required=True)
    p.add_argument("--path",type=pathlib.Path,required=True)
    a=p.parse_args()
    fixtures()
    require(a.path.is_file() and not a.path.is_symlink() and 0<a.path.stat().st_size<=MAX_JAR,"artifact_path")
    raw=a.path.read_bytes()
    if a.edition=="A":
        require(len(raw)==37371675 and digest(raw)==OUTER,"outer_identity")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            entries=checked_members(z,MAX_JAR)
            require(len(entries)==1 and entries[0].filename=="orgresource-0.1.0-SNAPSHOT.jar","outer_inventory")
            raw=bounded_read(z,entries[0],MAX_JAR)
    inspect_jar(raw,a.edition,a.edition=="A")

if __name__=="__main__":
    main()
