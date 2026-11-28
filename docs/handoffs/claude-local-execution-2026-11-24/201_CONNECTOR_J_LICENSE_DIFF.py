"""Exact public publisher/source LICENSE comparison; no distribution decision."""
import difflib
import hashlib
import io
import stat
import urllib.request
import zipfile

JAR_URL = "https://repo.maven.apache.org/maven2/com/mysql/mysql-connector-j/9.7.0/mysql-connector-j-9.7.0.jar"
SOURCE_URL = "https://raw.githubusercontent.com/mysql/mysql-connector-j/0aade1f13bcc98faf7dda5c02e782481eb291f62/LICENSE"

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def fetch(url, limit):
    require(url in (JAR_URL, SOURCE_URL), "unapproved URL")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    with opener.open(urllib.request.Request(url, headers={"User-Agent":"OrgResource-public-license-comparison"}), timeout=30) as response:
        require(response.status == 200 and response.geturl() == url, "unexpected response")
        data = response.read(limit + 1)
        require(len(data) <= limit, "oversize response")
        return data

def sha(data):
    return hashlib.sha256(data).hexdigest()

def compare(jar, source):
    require(sha(jar) == "0353648eaa1c91e0f4020c959abf756bc866ffd583df22ae6b6f6e0cbd43eb44", "publisher JAR differs from actual nested receipt")
    require(len(source) == 82899 and sha(source) == "1902c4042e3369173750fdd408318136ada41632c4074fac97bd4bd768c6d96a", "source LICENSE differs from pinned receipt")
    print("CONNECTOR_J_SOURCE_AND_BINARY_PINS_OK", flush=True)
    with zipfile.ZipFile(io.BytesIO(jar)) as z:
        matches = [x for x in z.infolist() if x.filename == "LICENSE"]
        require(len(matches) == 1, "missing or duplicate LICENSE")
        info = matches[0]
        mode = info.external_attr >> 16
        require(not info.is_dir() and stat.S_IFMT(mode) in (0, stat.S_IFREG) and not info.flag_bits & 1, "unsafe LICENSE member")
        require(info.file_size <= 131072, "oversize LICENSE")
        actual = z.read(info)
    require(len(actual) == 82896 and sha(actual) == "75d3a92b08c7bf9476bab5a8661e3abedc081463d85c93251aab60a5e0ad92ce", "nested LICENSE differs from prior receipt")
    print("CONNECTOR_J_MEMBER_PIN_OK:82896", flush=True)
    # Compare lines first for a bounded exact diff; byte offsets include original newlines.
    a, b = source.splitlines(keepends=True), actual.splitlines(keepends=True)
    def offsets(lines):
        out = [0]
        for line in lines:
            out.append(out[-1] + len(line))
        return out
    ao, bo = offsets(a), offsets(b)
    reconstructed = bytearray()
    changes = []
    for tag, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        reconstructed.extend(b"".join(a[i:j]) if tag == "equal" else b"".join(b[k:l]))
        if tag != "equal":
            left, right = source[ao[i]:ao[j]], actual[bo[k]:bo[l]]
            require(len(left)+len(right) <= 4096, "unexpected large difference; review privately")
            for op, x, y, u, v in difflib.SequenceMatcher(None, left, right, autojunk=False).get_opcodes():
                if op != "equal":
                    changes.append((op, ao[i]+x, ao[i]+y, bo[k]+u, bo[k]+v, left[x:y], right[u:v]))
    require(bytes(reconstructed) == actual and changes, "invalid diff reconstruction")
    for op, x, y, u, v, old, new in changes:
        print(f"CONNECTOR_J_DIFF:{op}:source[{x}:{y}]:member[{u}:{v}]:old_hex={old.hex()}:new_hex={new.hex()}")
    patched = bytearray(source)
    for _, x, y, _, _, _, new in reversed(changes):
        patched[x:y] = new
    require(bytes(patched) == actual, "byte edit replay differs")
    print(f"CONNECTOR_J_EXACT_DIFF_REPLAY_OK:{len(changes)}:delta={len(actual)-len(source)}")
    print("CONNECTOR_J_NO_LICENSE_ELECTION_NO_DISTRIBUTION")

if __name__ == "__main__":
    compare(fetch(JAR_URL, 8*1024*1024), fetch(SOURCE_URL, 128*1024))
