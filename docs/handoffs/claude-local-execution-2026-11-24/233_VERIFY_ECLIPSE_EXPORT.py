"""Verify exact Report233 Eclipse source projection and optional freshly rebuilt JAR.
Read-only; never extracts, starts an app, deploys or modifies the input.
Run with Python 3.11+ (standard library only). Native qualification separate.
"""
import argparse
import hashlib
import json
import re
import stat
import unicodedata
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

PRODUCT = "d3b5aa746ef6052d63e075a52b80559ccff5386f"
MANIFEST = Path(__file__).with_name("233_ECLIPSE_EXPORT_PINNED_MANIFEST.json")
MAX_FILE = 64 * 1024 * 1024
MAX_TOTAL = 512 * 1024 * 1024
MAX_ENTRIES = 20000


def require(condition, code):
    if not condition:
        raise ValueError(code)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def checked_name(name):
    require(name and len(name) <= 512 and not name.startswith("/") and "\\" not in name,
            "UNSAFE_PATH")
    pieces = name.split("/")
    for part in pieces:
        require(part not in ("", ".", "..") and not part.endswith((".", " ")) and
                all(ord(c) >= 32 and c not in '<>:"|?*' for c in part), "UNSAFE_PATH")
        require(not re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])",
                                 part.split(".")[0], re.I), "WINDOWS_DEVICE_PATH")
        require(unicodedata.normalize("NFC", part) == part, "NONCANONICAL_PATH")
    return name


def inventory(z, prefix=""):
    infos = z.infolist()
    require(len(infos) <= MAX_ENTRIES, "ENTRY_LIMIT")
    files, dirs, seen = {}, set(), set()
    total = 0
    for info in infos:
        name = info.filename
        require(info.orig_filename == name, "NUL_OR_TRUNCATED_NAME")
        isdir = info.is_dir()
        normalized = checked_name(name[:-1] if isdir else name)
        key = normalized.casefold()
        require(key not in seen, "DUPLICATE_OR_CASE_ALIAS")
        seen.add(key)
        mode = stat.S_IFMT(info.external_attr >> 16)
        require(mode in (0, stat.S_IFDIR if isdir else stat.S_IFREG), "NONREGULAR_ENTRY")
        require(not (info.flag_bits & 1), "ENCRYPTED_ENTRY")
        require(info.file_size <= MAX_FILE and (not isdir or info.file_size == 0), "MEMBER_LIMIT")
        total += info.file_size
        require(total <= MAX_TOTAL, "ARCHIVE_LIMIT")
        if prefix:
            if normalized == prefix and isdir:
                continue
            require(normalized.startswith(prefix + "/"), "OUTSIDE_PREFIX")
            normalized = normalized[len(prefix) + 1:]
        if isdir:
            dirs.add(normalized)
        else:
            files[normalized] = info
    # Require consistent spelling of every implicit ancestor; reject file/dir clashes.
    spelled = {}
    for name in list(files) + list(dirs):
        parts = name.split("/")
        for i in range(1, len(parts) + 1):
            ancestor = "/".join(parts[:i])
            previous = spelled.setdefault(ancestor.casefold(), ancestor)
            require(previous == ancestor, "ANCESTOR_CASE_ALIAS")
            if i < len(parts):
                require(ancestor not in files, "FILE_DIRECTORY_COLLISION")
    return files, dirs


def read(z, info):
    with z.open(info) as stream:
        data = stream.read(MAX_FILE + 1)
    require(len(data) == info.file_size and len(data) <= MAX_FILE, "READ_SIZE")
    return data


def verify_postman_project(data):
    require(len(data) <= 16384 and b"<!DOCTYPE" not in data.upper() and
            b"<!ENTITY" not in data.upper(), "PROJECT_XML_REFUSED")
    root = ET.fromstring(data)
    require(root.tag == "projectDescription" and not root.attrib, "PROJECT_ROOT")
    require(root.findtext("name") == "postman", "PROJECT_NAME")
    allowed = {"name", "comment", "projects", "buildSpec", "natures"}
    require(all(child.tag in allowed and not child.attrib and len(child) == 0
                for child in root), "PROJECT_LINK_OR_BUILDER")
    require(len({child.tag for child in root}) == len(root), "DUPLICATE_PROJECT_FIELD")
    require(all(not (root.findtext(key) or "").strip()
                for key in ("projects", "buildSpec", "natures")), "PROJECT_CONTENT")
    # Exact generated comment is not pinned; only a short fixed set is accepted.
    require((root.findtext("comment") or "").strip() in
            ("", "OrgResource Postman", "OrgResource Postman collections"), "PROJECT_COMMENT_REVIEW")


def count_requests(value):
    if isinstance(value, dict):
        return int("request" in value) + sum(count_requests(v) for v in value.values())
    if isinstance(value, list):
        return sum(count_requests(v) for v in value)
    return 0


def verify_export(archive, manifest, prefix=""):
    require(manifest["format"] == 1 and manifest["productSha"] == PRODUCT, "SOURCE_PIN")
    entries = manifest["files"]
    required = {row["path"]: row for row in entries}
    require(len(entries) == len(required) == 217, "MANIFEST_COUNT")
    generated = {"postman/.project"}
    require(manifest["generated"] == sorted(generated), "GENERATED_CONTRACT")
    expected = set(required) | generated
    ancestors = {"/".join(name.split("/")[:i]) for name in expected
                 for i in range(1, len(name.split("/")))}
    migration_bytes = {}
    with zipfile.ZipFile(archive) as z:
        files, dirs = inventory(z, prefix)
        require(set(files) == expected and dirs <= ancestors, "EXPORT_MEMBERSHIP")
        for name, row in required.items():
            data = read(z, files[name])
            require(len(data) == row["bytes"] and git_blob(data) == row["blob"],
                    "TRACKED_BLOB_MISMATCH:" + name)
            if re.fullmatch(r"backend/src/main/resources/db/(?:cpx-)?migration/V\d+__.*\.sql", name):
                migration_bytes[name.removeprefix("backend/src/main/resources/")] = data
        verify_postman_project(read(z, files["postman/.project"]))
        collection_names = ["C3-28-Operations", "C6a-Reporting", "V7-Supplementary", "CPX-Candidate"]
        counts = [count_requests(json.loads(read(z, files[
            "postman/OrgResource-Extended-" + name + ".postman_collection.json"])))
                  for name in collection_names]
        require(counts == [48, 12, 126, 145], "POSTMAN_REQUEST_COUNT")
        require(len(migration_bytes) == 11, "MIGRATION_COUNT")
    return migration_bytes, {"status": "SOURCE_PROJECTION_MATCH_ONLY", "sourceSha": PRODUCT,
        "archiveSha256": digest(archive), "files": len(expected), "trackedFiles": len(required),
        "explicitDirectoryEntries": len(dirs), "archiveMembers": len(z.infolist()),
        "postmanRequests": sum(counts), "migrations": len(migration_bytes)}


def verify_jar(jar, migrations, dist):
    # The caller supplies dist from the clean extracted archive build, not repo cache.
    require(dist.is_dir() and not dist.is_symlink(), "DIST_REQUIRED")
    dist_files = {}
    for path in dist.rglob("*"):
        require(not path.is_symlink() and not getattr(path, "is_junction", lambda: False)(),
                "DIST_LINK")
        if path.is_file():
            name = checked_name(path.relative_to(dist).as_posix())
            require(path.stat().st_size <= MAX_FILE, "DIST_MEMBER_LIMIT")
            dist_files[name] = path
    require("index.html" in dist_files and any(x.startswith("assets/") for x in dist_files),
            "DIST_ASSETS_MISSING")
    with zipfile.ZipFile(jar) as z:
        files, _ = inventory(z)
        migration_prefix = "BOOT-INF/classes/"
        actual = {n.removeprefix(migration_prefix) for n in files
                  if n.startswith((migration_prefix + "db/migration/", migration_prefix + "db/cpx-migration/"))}
        require(actual == set(migrations), "JAR_MIGRATION_INVENTORY")
        for name, data in migrations.items():
            require(read(z, files[migration_prefix + name]) == data, "JAR_MIGRATION_BYTES:" + name)
        static_prefix = "BOOT-INF/classes/static/"
        static = {n.removeprefix(static_prefix) for n in files if n.startswith(static_prefix)}
        require(static == set(dist_files), "JAR_STATIC_INVENTORY")
        for name, path in dist_files.items():
            require(read(z, files[static_prefix + name]) == path.read_bytes(), "JAR_STATIC_BYTES:" + name)
        app_classes = [n for n in files if n.startswith("BOOT-INF/classes/") and n.endswith(".class")]
        require(app_classes, "JAR_APPLICATION_CLASSES_MISSING")
        for name in app_classes:
            data = read(z, files[name])
            require(data[:4] == b"\xca\xfe\xba\xbe" and int.from_bytes(data[6:8], "big") == 65,
                    "JAR_JAVA21_BYTECODE:" + name)
    return {"jarSha256": digest(jar), "staticFiles": len(static),
            "java21ApplicationClasses": len(app_classes), "jarMigrationBytesMatch": True}


def self_test():
    import io
    def make(items):
        memory = io.BytesIO()
        with zipfile.ZipFile(memory, "w") as z:
            for name, data in items:
                member = zipfile.ZipInfo(name)
                # Fixture only: keep deliberately invalid separators in both ZIP headers.
                member.filename = name
                z.writestr(member, data)
        memory.seek(0)
        return memory
    with zipfile.ZipFile(make([("backend/", b""), ("backend/pom.xml", b"x")])) as z:
        require(set(inventory(z)[0]) == {"backend/pom.xml"}, "SELF_TEST_POSITIVE")
    good = b"<projectDescription><name>postman</name><comment></comment><projects/><buildSpec/><natures/></projectDescription>"
    verify_postman_project(good)
    bad = [("../x",), ("C:/x",), ("backend\\pom.xml",), ("CON.txt",), ("a. ",),
           ("x", "X"), ("a/x", "A/y"), ("a", "a/x")]
    for names in bad:
        fixture = make([(n, b"x") for n in names])
        if "\\" in names[0]:
            require(fixture.getvalue().count(names[0].encode("ascii")) == 2,
                    "SELF_TEST_MALFORMED_FIXTURE")
        try:
            with zipfile.ZipFile(fixture) as z:
                inventory(z)
        except ValueError:
            continue
        raise ValueError("SELF_TEST_MISSING_REFUSAL")
    for invalid in (good.replace(b"<projects/>", b"<linkedResources/>"),
                    good.replace(b"<name>postman", b"<name>legacy"),
                    good.replace(b"<buildSpec/>", b"<buildSpec><buildCommand/></buildSpec>")):
        try:
            verify_postman_project(invalid)
        except ValueError:
            continue
        raise ValueError("SELF_TEST_PROJECT_REFUSAL")
    print(json.dumps({"positive": 2, "negative": 11, "status": "SYNTHETIC_ONLY"}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path)
    parser.add_argument("--prefix", choices=["OrgResource Software"], default="")
    parser.add_argument("--jar", type=Path)
    parser.add_argument("--dist", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        require(not args.archive and not args.jar and not args.dist, "SELF_TEST_ARGS")
        self_test()
        return
    require(args.archive and bool(args.jar) == bool(args.dist), "ARCHIVE_AND_PAIRED_JAR_DIST_REQUIRED")
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    migrations, result = verify_export(args.archive, manifest, args.prefix)
    if args.jar:
        result.update(verify_jar(args.jar, migrations, args.dist))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile, ET.ParseError) as error:
        # No raw input contents or secret-bearing exception details in shared logs.
        print("ECLIPSE_EXPORT_REFUSED:", type(error).__name__)
        if isinstance(error, ValueError) and re.fullmatch(r"[A-Z0-9_]+(?::[A-Za-z0-9_./-]+)?", str(error)):
            print(str(error))
        raise SystemExit(1)
