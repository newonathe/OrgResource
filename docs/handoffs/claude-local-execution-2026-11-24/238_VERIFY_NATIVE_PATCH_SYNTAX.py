"""Check actual Windows patch application and syntax; never execute the fixture/backup."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

PRODUCT = "d3b5aa746ef6052d63e075a52b80559ccff5386f"
HANDOFF = "docs/handoffs/claude-local-execution-2026-11-24/"
SOURCES = {
    "scripts/verify-cpx-candidate-windows.py": "1e5530583ccca15c170541570db4fa69440d8e64",
    "scripts/extended-c-backup.ps1": "a909fc2a4b3818f8dec318ab9d12ac49d0bd5fb8",
}
PATCHES = {
    "228_DIRECTED_RECOVERY_PROBE.patch": "3011f289e85129d23ea9fec2af7f658f2f507c98",
    "229_REQUIREMENT_FORECAST_PROBE.patch": "7d3096f9387b0d61cf48b77419a1218d31128cf8",
    "231_V11_ENCRYPTED_BACKUP_MODE.patch": "efb6be1aa84b37089c02545ecf42d361aff50644",
    "232_V11_INDEPENDENT_RESTORE_HARNESS.patch": "b9a50313e94e71944841286b577be6d163a4660c",
}
def git(*args):
    return subprocess.check_output(["git", *args])
def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()
def checked_bytes(ref, path, sha):
    data = git("cat-file", "blob", ref + ":" + path)
    assert blob(data) == sha
    print("EXACT_BLOB", path, sha, flush=True)
    return data
def run(args, cwd, env=None):
    subprocess.run(args, cwd=cwd, env=env, check=True)
def main():
    assert os.name == "nt" and __debug__ and sys.version_info >= (3, 11)
    assert os.environ.get("GITHUB_ACTIONS") == "true"
    head = git("rev-parse", "HEAD").decode().strip()
    assert head == os.environ["GITHUB_SHA"]
    print("PATCH_SYNTAX_HEAD", head, PRODUCT, sys.version, flush=True)
    sources = {p: checked_bytes(PRODUCT, p, h) for p, h in SOURCES.items()}
    with tempfile.TemporaryDirectory(prefix="orgresource-native-patch-", dir=os.environ["RUNNER_TEMP"]) as tmp:
        root = Path(tmp)
        patches = {}
        for name, sha in PATCHES.items():
            patch = root / name
            patch.write_bytes(checked_bytes("HEAD", HANDOFF + name, sha))
            patches[name[:3]] = patch
        for label, sequence in (("restore-only", ("231", "232")), ("combined", ("228", "229", "231", "232"))):
            work = root / label
            work.mkdir()
            for name, data in sources.items():
                dest = work / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
            run(["git", "init", "-q"], work)
            for number in sequence:
                run(["git", "-c", "core.autocrlf=false", "apply", "--check", str(patches[number])], work)
                run(["git", "-c", "core.autocrlf=false", "apply", str(patches[number])], work)
                print("ACTUAL_GIT_APPLY", label, number, flush=True)
            py = work / "scripts/verify-cpx-candidate-windows.py"
            ps = work / "scripts/extended-c-backup.ps1"
            assert set(p.relative_to(work).as_posix() for p in (work / "scripts").rglob("*") if p.is_file()) == set(SOURCES)
            run([sys.executable, "-m", "py_compile", str(py)], work)
            print("ACTUAL_PYTHON_COMPILE", label, blob(py.read_bytes()), flush=True)
            env = dict(os.environ, CPX_PARSE_FILE=str(ps))
            parse = "$ErrorActionPreference='Stop'; if($PSVersionTable.PSVersion -lt [version]'7.4'){throw 'PowerShell 7.4 required'}; $tokens=$null; $errors=$null; $null=[System.Management.Automation.Language.Parser]::ParseFile($env:CPX_PARSE_FILE,[ref]$tokens,[ref]$errors); if($errors.Count -ne 0){$errors | ForEach-Object { Write-Output $_.Message }; exit 1}; Write-Output ('PARSE_ONLY_OK '+$PSVersionTable.PSVersion)"
            run(["pwsh", "-NoProfile", "-NonInteractive", "-Command", parse], work, env)
            print("ACTUAL_POWERSHELL_PARSE", label, blob(ps.read_bytes()), flush=True)
        print("NO_FIXTURE_OR_BACKUP_EXECUTION", True, flush=True)
    assert not root.exists()
    print("PATCH_SYNTAX_TEMP_CLEANUP", True, flush=True)
if __name__ == "__main__":
    main()
