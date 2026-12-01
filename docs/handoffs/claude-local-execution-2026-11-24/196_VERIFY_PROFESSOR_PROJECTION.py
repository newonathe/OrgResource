"""Ephemeral professor projection verification; never publishes an archive."""
import collections
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import tempfile
import unicodedata
import zipfile

PINS = {
    "A": ("7f8c0746da18fd54b47f430ac1435ac36e605d67", "01 - Course Final A", 504, 116),
    "C": ("677e98f01e6d067350c1198790210925b2bb1e6f", "02 - Extended C", 962, 175),
}
MANIFEST = Path(__file__).with_name("189_PROFESSOR_SOFTWARE_PROJECTION_CANDIDATE.json")
MANIFEST_BLOB = "12597ba5b6f6387d3edf015caae9ad550a27e245"

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.PIPE)

def blob_hash(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def path_key(path):
    require(isinstance(path, str) and path and path.isascii(), "non-ASCII or empty path")
    parts = path.split("/")
    require(all(p and p not in (".", "..") and p[-1] not in " ." for p in parts), "unsafe component")
    for p in parts:
        require(not re.search(r'[<>:"\\|?*\x00-\x1f\x7f]', p), "unsafe character")
        require(p.casefold() != ".git", "git administrative path")
        require(not re.fullmatch(r"(?i)(CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])(?:\..*)?", p), "reserved device")
    return unicodedata.normalize("NFC", path).casefold()

def tree_entries(ref):
    out = {}
    for record in git("ls-tree", "-r", "-l", "-z", ref).split(b"\0"):
        if not record:
            continue
        meta, name = record.split(b"\t", 1)
        mode, kind, sha, size = meta.decode("ascii").split()
        require(kind == "blob", "non-blob tree entry")
        path = name.decode("utf-8")
        require(path not in out, "duplicate source path")
        out[path] = (sha, mode, int(size))
    return out

def inventory(rows):
    expected = {}
    seen_source = set()
    seen_keys = set()
    counts = collections.Counter()
    for row in rows:
        edition = row["edition"]
        ref, prefix, _, _ = PINS[edition]
        require(row["ref"] == ref, "unexpected source pin")
        source = row["path"]
        require((edition, source) not in seen_source, "duplicate source row")
        seen_source.add((edition, source))
        status = row["status"]
        require(status in {"INCLUDE_CANDIDATE", "EXCLUDE", "HOLD_OPERATOR"}, "unknown disposition")
        counts[edition, status] += 1
        if status != "INCLUDE_CANDIDATE":
            require(row["dest"] == "", "excluded entry has destination")
            continue
        require(row["dest"] == prefix + "/" + source, "destination/source mismatch")
        key = path_key(row["dest"])
        require(key not in seen_keys, "case-insensitive duplicate")
        seen_keys.add(key)
        require(row["mode"] in ("100644", "100755"), "not a regular file")
        require(re.fullmatch("[0-9a-f]{40}", row["sha"]) is not None, "invalid blob SHA")
        require(type(row["size"]) is int and 0 <= row["size"] <= 8 * 1024 * 1024, "unexpected size")
        expected[row["dest"]] = row
    for key in seen_keys:
        parts = key.split("/")
        require(not any("/".join(parts[:i]) in seen_keys for i in range(1, len(parts))), "file-directory conflict")
    require(counts == {("A","INCLUDE_CANDIDATE"):116,("A","EXCLUDE"):388,("C","INCLUDE_CANDIDATE"):175,("C","EXCLUDE"):785,("C","HOLD_OPERATOR"):2}, "disposition counts")
    return expected

def check_archive(archive, expected):
    with zipfile.ZipFile(archive) as z:
        infos = z.infolist()
        seen = set()
        for info in infos:
            key = path_key(info.filename)
            require(key not in seen, "duplicate ZIP name")
            seen.add(key)
            require(info.filename in expected, "unexpected ZIP member")
            row = expected[info.filename]
            require(not info.is_dir() and info.create_system == 3, "non-Unix regular member")
            mode = info.external_attr >> 16
            require(stat.S_ISREG(mode) and stat.S_IMODE(mode) == int(row["mode"],8) & 0o777, "archive mode mismatch")
            require(not info.flag_bits & 1 and info.file_size == row["size"], "encrypted or size mismatch")
            require(blob_hash(z.read(info)) == row["sha"], "archive blob mismatch")
        require(len(infos) == len(expected), "archive member count mismatch")
        require(z.testzip() is None, "archive CRC failure")

def refuses(fn, label):
    try:
        fn()
    except ValueError:
        print("PROJECTION_REFUSAL_OK:" + label)
    else:
        raise AssertionError("unexpected acceptance: " + label)

def main():
    require(blob_hash(MANIFEST.read_bytes()) == MANIFEST_BLOB, "manifest bytes mismatch")
    document = json.loads(MANIFEST.read_bytes())
    require(document["schema"] == "orgresource-professor-projection-candidate-v1", "manifest schema")
    require(document["status"] == "SOURCE_METADATA_ONLY_NOT_RELEASE_AUTHORIZATION", "manifest authority")
    rows = document["rows"]
    expected = inventory(rows)
    for edition, (ref, _, total, included) in PINS.items():
        require(git("rev-parse", ref + "^{commit}").decode().strip() == ref, "source ref mismatch")
        actual = tree_entries(ref)
        listed = {r["path"]: (r["sha"],r["mode"],r["size"]) for r in rows if r["edition"] == edition}
        require(len(actual) == total and listed == actual, "exact tree disagreement")
        require(sum(r["edition"] == edition for r in expected.values()) == included, "include count")
        print(f"PROJECTION_TREE_OK:{edition}:{total}:{included}:{ref}")
    for name in ("../escape", "/absolute", "C:/drive", "a\\b", "a/../b", "a/CON.txt", "a/x.", "a/.git/config"):
        refuses(lambda n=name: path_key(n), "unsafe-path")
    with tempfile.TemporaryDirectory(prefix="orgresource-projection-") as work:
        root = Path(work) / "01 - OrgResource Software"
        root.mkdir()
        archive = Path(work) / "ephemeral-projection.zip"
        for dest, row in sorted(expected.items()):
            data = git("cat-file", "blob", row["sha"])
            require(len(data) == row["size"] and blob_hash(data) == row["sha"], "source blob mismatch")
            target = root.joinpath(*PurePosixPath(dest).parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as handle:
                handle.write(data)
            os.chmod(target, int(row["mode"], 8) & 0o777)
        actual_files = {x.relative_to(root).as_posix() for x in root.rglob("*") if x.is_file()}
        require(actual_files == set(expected), "materialized membership mismatch")
        with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as z:
            for dest, row in sorted(expected.items()):
                target = root.joinpath(*PurePosixPath(dest).parts)
                require(target.is_file() and not target.is_symlink(), "materialized not regular")
                data = target.read_bytes()
                require(blob_hash(data) == row["sha"] and len(data) == row["size"], "materialized bytes mismatch")
                require(stat.S_IMODE(target.stat().st_mode) == int(row["mode"],8) & 0o777, "materialized mode mismatch")
                z.write(target, dest)
        check_archive(archive, expected)
        print("PROJECTION_ARCHIVE_OK:291:" + hashlib.sha256(archive.read_bytes()).hexdigest())
        # Fictional mutated archive tests: never extract attacker-controlled entries.
        tiny = b"fictional\n"
        sample = {"safe.txt":{"mode":"100644","sha":blob_hash(tiny),"size":len(tiny)}}
        def fixture(name, entries):
            path = Path(work) / name
            with zipfile.ZipFile(path,"x") as z:
                for member,data,mode in entries:
                    info = zipfile.ZipInfo(member)
                    info.create_system = 3
                    info.external_attr = mode << 16
                    z.writestr(info,data)
            return path
        good = [("safe.txt",tiny,stat.S_IFREG|0o644)]
        check_archive(fixture("good.zip",good),sample)
        refuses(lambda:check_archive(fixture("extra.zip",good+[("extra.txt",tiny,stat.S_IFREG|0o644)]),sample),"extra-member")
        refuses(lambda:check_archive(fixture("changed.zip",[("safe.txt",b"fictional?",stat.S_IFREG|0o644)]),sample),"changed-bytes")
        refuses(lambda:check_archive(fixture("link.zip",[("safe.txt",tiny,stat.S_IFLNK|0o644)]),sample),"symlink")
        refuses(lambda:check_archive(fixture("empty.zip",[]),sample),"missing-member")
    require(not Path(work).exists(), "temporary root survives")
    print("PROJECTION_EPHEMERAL_CLEANUP_OK")
    print("PROJECTION_NO_DISTRIBUTION_NO_BUILD")

if __name__ == "__main__":
    main()
