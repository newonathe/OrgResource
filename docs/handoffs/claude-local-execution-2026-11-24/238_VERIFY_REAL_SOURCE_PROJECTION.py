"""Ephemeral exact Git-source projection and extracted build; not an Eclipse export."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

PRODUCT = "d3b5aa746ef6052d63e075a52b80559ccff5386f"
HANDOFF = "docs/handoffs/claude-local-execution-2026-11-24/"
PINS = {
    "233_VERIFY_ECLIPSE_EXPORT.py": "eb5d0524b9d6adf3483a9143f75eeafd87505994",
    "233_ECLIPSE_EXPORT_PINNED_MANIFEST.json": "914898f95c5fb855fcf7c0849863ce5500444354",
}

def git(*args):
    return subprocess.check_output(["git", *args])

def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def run(args, cwd):
    print("EXECUTE", " ".join(args), flush=True)
    subprocess.run(args, cwd=cwd, check=True)

def main():
    assert __debug__ and os.environ.get("GITHUB_ACTIONS") == "true"
    head = git("rev-parse", "HEAD").decode().strip()
    assert head == os.environ["GITHUB_SHA"]
    assert git("rev-parse", PRODUCT).decode().strip() == PRODUCT
    print("EXACT_SOURCE_PROJECTION_HEAD", head, PRODUCT, flush=True)
    with tempfile.TemporaryDirectory(prefix="orgresource-cpx-projection-", dir=os.environ["RUNNER_TEMP"]) as tmp:
        root = Path(tmp)
        for name, sha in PINS.items():
            data = git("cat-file", "blob", "HEAD:" + HANDOFF + name)
            assert blob(data) == sha
            (root / name).write_bytes(data)
            print("EXACT_TOOL_BLOB", name, sha, flush=True)
        spec = importlib.util.spec_from_file_location("verify", root / "233_VERIFY_ECLIPSE_EXPORT.py")
        v = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(v)
        manifest = json.loads((root / "233_ECLIPSE_EXPORT_PINNED_MANIFEST.json").read_bytes())
        assert manifest["productSha"] == PRODUCT and manifest["excluded"] == ["extended/frontend/README.md"]
        rows = manifest["files"]
        tree = {}
        for line in git("ls-tree", "-r", "-z", PRODUCT, "--", "extended/backend", "extended/frontend", "postman").split(b"\0"):
            if not line:
                continue
            metadata, name = line.split(b"\t", 1)
            mode, kind, sha = metadata.decode("ascii").split()
            tree[name.decode("utf-8")] = (mode, kind, sha)
        selected = {row["sourcePath"] for row in rows}
        assert len(selected) == len(rows) == 217
        assert {name for name in tree if name.startswith(("extended/backend/", "extended/frontend/"))} - set(manifest["excluded"]) == {name for name in selected if name.startswith("extended/")}
        archive = root / "source.zip"
        with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as z:
            for row in rows:
                name = row["sourcePath"]
                v.checked_name(row["path"])
                assert name == ("extended/" + row["path"] if row["path"].startswith(("backend/", "frontend/")) else row["path"])
                assert tree[name] == ("100644", "blob", row["blob"])
                data = git("cat-file", "blob", PRODUCT + ":" + name)
                assert len(data) == row["bytes"] and blob(data) == row["blob"]
                z.writestr(row["path"], data)
            z.writestr("postman/.project", b"<projectDescription><name>postman</name><comment>OrgResource Postman</comment><projects/><buildSpec/><natures/></projectDescription>")
        migrations, receipt = v.verify_export(archive, manifest)
        print("REAL_SOURCE_PROJECTION", json.dumps(receipt, sort_keys=True), flush=True)
        extracted = root / "extracted"
        extracted.mkdir()
        with zipfile.ZipFile(archive) as z:
            files, dirs = v.inventory(z)
            assert not dirs
            for name, info in files.items():
                target = extracted / name
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as stream:
                    stream.write(v.read(z, info))
        for row in rows:
            assert blob((extracted / row["path"]).read_bytes()) == row["blob"]
        assert not (extracted / "backend/target").exists()
        assert not (extracted / "frontend/node_modules").exists()
        assert not (extracted / "frontend/dist").exists()
        print("EXTRACTED_EXACT_SOURCE", len(files), flush=True)
        run(["node", "--version"], extracted)
        run(["npm", "--version"], extracted)
        run(["java", "-version"], extracted)
        run(["mvn", "--version"], extracted)
        run(["npm", "ci", "--no-audit", "--no-fund"], extracted / "frontend")
        run(["npm", "run", "build"], extracted / "frontend")
        run(["mvn", "-B", "-ntp", "-DskipTests", "clean", "package"], extracted / "backend")
        for row in rows:
            assert blob((extracted / row["path"]).read_bytes()) == row["blob"]
        jar = extracted / "backend/target/extended-backend-0.1.0-SNAPSHOT.jar"
        result = v.verify_jar(jar, migrations, extracted / "frontend/dist")
        assert v.digest(archive) == receipt["archiveSha256"]
        print("EXTRACTED_BUILD_JAR", json.dumps(result, sort_keys=True), flush=True)
    assert not root.exists()
    print("REAL_SOURCE_PROJECTION_TEMP_CLEANUP", True, flush=True)

if __name__ == "__main__":
    main()
