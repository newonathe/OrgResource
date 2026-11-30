import argparse
import contextlib
import hashlib
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.error
import urllib.request

# Run after packaging the isolated Extended C candidate. Every database
# process and every credential is made here for fictional data only.
parser = argparse.ArgumentParser(description="Verify packaged Extended C health probes on Windows.")
parser.add_argument("--confirm-fictional-disposable", action="store_true")
parser.add_argument("--candidate", action="store_true", help="Exercise a packaged CPX candidate after guarded offline migration.")
options = parser.parse_args()
if os.name != "nt" or not options.confirm_fictional_disposable or not __debug__:
    parser.error("Run on Windows without Python optimization and explicitly confirm the disposable fixture.")

base = Path(__file__).resolve().parents[3] / "target"
work = Path(tempfile.mkdtemp(prefix="OrgResource-Cpx09-")).resolve()
print("CPX09_PRIVATE_FIXTURE", work, flush=True)
data = work / "mysql"
data.mkdir()
mysql_home = Path(os.environ.get("MYSQL_HOME") or "C:/Program Files/MySQL/MySQL Server 8.0").resolve()
mysqld = mysql_home / "bin/mysqld.exe"
mysql = mysql_home / "bin/mysql.exe"
java_home = os.environ.get("JAVA_HOME")
java_on_path = shutil.which("java.exe")
java = Path(java_home, "bin", "java.exe") if java_home else Path(java_on_path or "")
jar = base / "extended-backend-0.1.0-SNAPSHOT.jar"
assert jar.is_file() and mysqld.is_file() and mysql.is_file() and java.is_file()
schema = ("orgresource_cpx_" if options.candidate else "orgresource_c1_cpx09_") + secrets.token_hex(6)
env = {k: v for k, v in os.environ.items()
       if not k.upper().startswith(("ORG_", "ORGRESOURCE_", "EXT_", "C1_", "CPX_", "SPRING_",
                                    "JAVA_TOOL_OPTIONS", "JDK_JAVA_OPTIONS", "_JAVA_OPTIONS", "MYSQL"))}
env["MYSQL_TEST_LOGIN_FILE"] = str(work / "absent.cnf")
runtime = subprocess.run([str(java), "-version"], env=env, capture_output=True, text=True,
                         check=True, timeout=10)
assert re.search(r'(?m)^(?:openjdk|java) version "21[.]', runtime.stderr)

def port():
    with socket.socket() as candidate:
        candidate.bind(("127.0.0.1", 0))
        return candidate.getsockname()[1]

db_port, app_port = port(), port()
while app_port == db_port:
    app_port = port()

def listeners(number):
    actual = subprocess.check_output([r"C:\Windows\System32\netstat.exe", "-ano", "-p", "tcp"],
                                     text=True, timeout=10)
    return [(fields[1], int(fields[4])) for line in actual.splitlines() if len(fields := line.split()) == 5
            and fields[0] == "TCP" and fields[1].rsplit(":", 1)[-1] == str(number)
            and fields[2] in {"0.0.0.0:0", "[::]:0"}]

def owned(process, number):
    assert process.poll() is None
    observed = listeners(number)
    if not observed:
        return False
    assert observed == [(f"127.0.0.1:{number}", process.pid)]
    return process.poll() is None

@contextlib.contextmanager
def launch(command, number, label, child_env):
    assert not listeners(number)
    with (work / (label + ".log")).open("xb") as log:
        process = subprocess.Popen([str(a) for a in command], env=child_env, cwd=work,
                                   stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                                   creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            deadline = time.monotonic() + 75
            while not owned(process, number):
                assert time.monotonic() < deadline
                time.sleep(.35)
            yield process
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=20)
            assert not listeners(number)

def sql(db, statement):
    assert owned(db, db_port)
    command = [str(mysql), "--no-defaults", "--protocol=TCP", "--host=127.0.0.1", f"--port={db_port}",
               "--user=root", "--skip-password", "--connect-timeout=2", "--batch", "--raw", "--skip-column-names"]
    result = subprocess.run(command, input=statement, capture_output=True, text=True, env=env,
                            cwd=work, timeout=20)
    if result.returncode:
        (work / "mysql-client.log").write_text(result.stderr, encoding="utf-8")
        raise RuntimeError("Private fictional MySQL client failure")
    return result.stdout.strip()

def probe(app, path, method="GET", cookie=None):
    assert owned(app, app_port)
    request = urllib.request.Request(f"http://127.0.0.1:{app_port}{path}", method=method)
    if cookie:
        request.add_header("Cookie", f"ORGSESSION={cookie}")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    health_path = path in ("/internal/health/live", "/internal/health/ready")
    started = time.monotonic()
    try:
        response = opener.open(request, timeout=3 if health_path else 15)
    except urllib.error.HTTPError as failure:
        response = failure
    with response:
        payload = response.read()
        if health_path and response.status in (200, 503):
            assert not payload and "no-store" in response.headers["cache-control"]
            assert response.headers.get("Set-Cookie") is None
            assert time.monotonic() - started < 2
        return response.status

def expect_ready(app, status):
    deadline = time.monotonic() + 23
    while time.monotonic() < deadline:
        if probe(app, "/internal/health/ready") == status:
            return
        time.sleep(.35)
    raise AssertionError(f"expected readiness HTTP {status}")

server = [mysqld, "--no-defaults", f"--basedir={mysql_home}", f"--datadir={data}",
          "--console", "--no-monitor", "--skip-log-bin"]
with (work / "mysql-initialize.log").open("xb") as log:
    subprocess.run([str(item) for item in server + ["--initialize-insecure"]], env=env, cwd=work,
                   stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                   creationflags=subprocess.CREATE_NO_WINDOW, check=True, timeout=150)
server += [f"--port={db_port}", "--bind-address=127.0.0.1", "--mysqlx=0"]
command = [java, "-jar", jar]
owner_password, migration_password, app_password = [secrets.token_hex(24) for _ in range(3)]
jdbc_url = f"jdbc:mysql://127.0.0.1:{db_port}/{schema}?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC"
app_env = env | dict(EXT_DB_URL=jdbc_url, EXT_DB_MIGRATION_URL=jdbc_url,
                     EXT_DB_MIGRATION_USER="fixture_ddl", EXT_DB_MIGRATION_PASSWORD=migration_password,
                     EXT_DB_USER="fixture_ddl", EXT_DB_PASSWORD=migration_password,
                     EXT_SMS_ENABLED="false", EXT_REMINDER_MODE="DISABLED", EXT_SERVER_PORT=str(app_port),
                     SPRING_PROFILES_ACTIVE="c1-test", EXT_SCHEDULER_DELAY_MS="86400000")
with contextlib.ExitStack() as managed:
    db_stack = managed.enter_context(contextlib.ExitStack())
    db = db_stack.enter_context(launch(server, db_port, "mysql-start", env))
    assert sql(db, "SELECT VERSION();") == "8.0.46"
    server_uuid, data_dir = sql(db, "SELECT @@server_uuid, @@datadir;").split("\t")
    assert Path(data_dir).resolve() == data
    sql(db, f"CREATE DATABASE {schema} CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;"
            f"CREATE USER 'fixture_app'@'127.0.0.1' IDENTIFIED BY '{app_password}';"
            f"CREATE USER 'fixture_ddl'@'127.0.0.1' IDENTIFIED BY '{migration_password}';"
            f"GRANT ALL PRIVILEGES ON {schema}.* TO 'fixture_ddl'@'127.0.0.1';")
    bootstrap = app_env | dict(EXT_BOOTSTRAP_SLUG="cpx09-fictional", EXT_BOOTSTRAP_ORG_NAME="Fictional Ops",
                               EXT_BOOTSTRAP_USERNAME="fixture-owner", EXT_BOOTSTRAP_DISPLAY_NAME="Fixture Owner",
                               EXT_BOOTSTRAP_PASSWORD=owner_password)
    with (work / "private-bootstrap.log").open("xb") as log:
        subprocess.run([str(item) for item in command + ["--bootstrap"]], env=bootstrap, cwd=work,
                       stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                       creationflags=subprocess.CREATE_NO_WINDOW, check=True, timeout=150)
    if options.candidate:
        migration_env = env | dict(CPX_MIGRATION_URL=f"jdbc:mysql://127.0.0.1:{db_port}/{schema}",
                                   CPX_MIGRATION_SERVER_UUID=server_uuid,
                                   CPX_MIGRATION_USER="fixture_ddl", CPX_MIGRATION_PASSWORD=migration_password,
                                   CPX_MIGRATION_CONFIRM=f"MIGRATE FICTIONAL {schema}")
        with (work / "candidate-migration.log").open("xb") as log:
            subprocess.run([str(item) for item in command + ["--migrate-cpx-candidate"]],
                           env=migration_env, cwd=work, stdin=subprocess.DEVNULL, stdout=log,
                           stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW,
                           check=True, timeout=150)
        assert int(sql(db, f"SELECT COUNT(*) FROM {schema}.flyway_schema_history WHERE success=1;")) > 7
        app_env["SPRING_PROFILES_ACTIVE"] = "c1-test,cpx-candidate"
    for table in sql(db, f"USE {schema}; SHOW TABLES").splitlines():
        assert re.fullmatch("[a-z0-9_]+", table, re.IGNORECASE)
        rights = {"flyway_schema_history": "SELECT", "stock_movement": "SELECT,INSERT",
                  "audit_event": "SELECT,INSERT"}.get(table, "SELECT,INSERT,UPDATE,DELETE")
        sql(db, f"GRANT {rights} ON {schema}.\x60{table}\x60 TO 'fixture_app'@'127.0.0.1';")
    app_env.update(EXT_DB_USER="fixture_app", EXT_DB_PASSWORD=app_password)
    command += ["--c1.governance-expiry-delay-ms=86400000"]
    if not options.candidate:
        command += ["--spring.flyway.enabled=false"]
    with launch(command, app_port, "app-disabled", app_env) as app:
        disabled = tuple(probe(app, path) for path in ("/internal/health/live", "/internal/health/ready"))
        assert all(status in (401, 403, 404) for status in disabled), disabled
        assert probe(app, "/api/departments") == 401
    print("CPX09_DISABLED_BY_DEFAULT", disabled, flush=True)
    app = managed.enter_context(launch(command, app_port, "app-enabled",
                                      app_env | {"C1_OPS_HEALTH_ENABLED": "true"}))
    def session_snapshot():
        return (
            sql(db, f"SELECT * FROM {schema}.SPRING_SESSION ORDER BY PRIMARY_ID;"),
            sql(db, f"SELECT SESSION_PRIMARY_ID,ATTRIBUTE_NAME,HEX(ATTRIBUTE_BYTES) "
                    f"FROM {schema}.SPRING_SESSION_ATTRIBUTES ORDER BY SESSION_PRIMARY_ID,ATTRIBUTE_NAME;"),
        )

    before_probes = session_snapshot()
    expect_ready(app, 200)
    fake_session = secrets.token_hex(16)
    assert probe(app, "/internal/health/live", "HEAD", fake_session) == 200
    assert probe(app, "/internal/health/ready", "HEAD", fake_session) == 200
    assert session_snapshot() == before_probes
    assert probe(app, "/internal/health/ready", "POST", fake_session) == 403
    adjacent = probe(app, "/internal/health/ready/details")
    assert adjacent in (401, 403, 404), adjacent
    assert probe(app, "/api/departments") == 401
    after_ordinary_routes = session_snapshot()
    print("CPX09_EXACT_STATELESS_STATUS_ROUTES", flush=True)
    history = f"{schema}.flyway_schema_history"
    affected_version = "8" if options.candidate else "6"
    checksum = int(sql(db, f"SELECT checksum FROM {history} WHERE version='{affected_version}';"))
    sql(db, f"UPDATE {history} SET checksum={checksum ^ 1} WHERE version='{affected_version}';")
    expect_ready(app, 503)
    assert probe(app, "/internal/health/live") == 200
    sql(db, f"UPDATE {history} SET checksum={checksum} WHERE version='{affected_version}';")
    expect_ready(app, 200)
    org = f"{schema}.organization"
    sql(db, f"UPDATE {org} SET demo_dataset_id='orgresource-c8-plan-v1-000000000000-000000000000-small', "
            "demo_reference_key='fictional', demo_source_sha=REPEAT('1',64), demo_plan_sha=REPEAT('2',64), "
            "demo_as_of='2026-11-29';")
    expect_ready(app, 503)
    sql(db, f"UPDATE {org} SET demo_dataset_id=NULL,demo_reference_key=NULL,demo_source_sha=NULL,"
            "demo_plan_sha=NULL,demo_as_of=NULL;")
    expect_ready(app, 200)
    print("CPX09_SCHEMA_AND_PROVENANCE_REFUSED_RESTORED", flush=True)
    db_stack.close()
    expect_ready(app, 503)
    assert probe(app, "/internal/health/live", cookie=fake_session) == 200
    db = db_stack.enter_context(launch(server, db_port, "mysql-restart", env))
    assert sql(db, "SELECT @@server_uuid;") == server_uuid
    expect_ready(app, 200)
    assert session_snapshot() == after_ordinary_routes
assert not listeners(db_port) and not listeners(app_port)
log = (work / "app-enabled.log").read_text(encoding="utf-8", errors="replace")
for state in ("READY", "SCHEMA_UNAVAILABLE", "PROVENANCE_UNAVAILABLE"):
    assert "Extended C readiness changed: " + state in log
print("CPX09_WINDOWS_REAL_MYSQL_RECOVERY_WITH_NO_SESSIONS", hashlib.sha256(jar.read_bytes()).hexdigest())
