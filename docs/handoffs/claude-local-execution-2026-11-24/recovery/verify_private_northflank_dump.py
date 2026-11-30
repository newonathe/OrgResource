"""Owner-operated isolated Windows MySQL 8.0.46 dump recovery.
Public-safe harness only. No private inputs in Git. Native execution NOT_RUN.
Never point this at an existing database. No application startup or migration.
"""
import argparse
import csv
import gzip
import hashlib
import io
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time

Q = chr(96)
IDENT = re.compile(r"[A-Za-z0-9_]{1,64}\Z")
CORE = {"department", "project", "resource", "resource_requirement",
        "allocation", "flyway_schema_history"}
V7_TABLES = CORE | {"organization", "user_account", "local_credential",
    "account_recovery_code", "membership", "invitation", "ownership_transfer",
    "idempotency_key", "spring_session", "spring_session_attributes", "audit_event", "stock_movement"}
CAP = 32 * 1024 * 1024


class Stop(Exception):
    pass


def require(ok, code):
    if not ok:
        raise Stop(code)


def ident(s):
    require(bool(IDENT.fullmatch(s)), "UNSUPPORTED_IDENTIFIER")
    return Q + s + Q


def dump_markers(dump):
    """Inspect ASCII mysqldump markers without decoding binary payload bytes."""
    table_re = re.compile(
        rb"(?im)^\s*CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?"
        rb"(?:(?:\x60([A-Za-z0-9_]+)\x60)\.)?\x60([A-Za-z0-9_]+)\x60")
    matches = [(schema.decode("ascii"), name.decode("ascii"))
               for schema, name in table_re.findall(dump)]
    tables = {name for _, name in matches}
    require(len(matches) == len(tables) == 18 and CORE <= tables, "DUMP_TABLE_MARKERS")
    for name in tables:
        ident(name)
    # Conventional dump headers only; never rewrite or decode the full SQL.
    use = {s.decode("ascii") for s in re.findall(
        rb"(?im)^\s*USE\s+\x60([A-Za-z0-9_]+)\x60\s*;", dump)}
    create = {s.decode("ascii") for s in re.findall(
        rb"(?im)^\s*CREATE\s+(?:DATABASE|SCHEMA)\s+"
        rb"(?:(?:IF\s+NOT\s+EXISTS|/\*![0-9]+\s+IF\s+NOT\s+EXISTS\s*\*/)\s+)?"
        rb"\x60([A-Za-z0-9_]+)\x60", dump)}
    scopes = use | create | {schema for schema, _ in matches if schema}
    require(len(scopes) <= 1, "MULTIPLE_DUMP_SCHEMAS")
    schema = next(iter(scopes), "recovery" + secrets.token_hex(8))
    ident(schema)
    require(schema.lower() not in {"mysql", "sys", "information_schema", "performance_schema"},
            "SYSTEM_SCHEMA_REFUSED")
    require(not create or create == use == {schema}, "UNSUPPORTED_CREATE_DATABASE_HEADER")
    return tables, schema, create


def normalized_names(names, mode):
    require(mode in (0, 1, 2), "UNSUPPORTED_IDENTIFIER_CASE_MODE")
    for name in names:
        ident(name)
    normalized = {name if mode == 0 else name.lower() for name in names}
    require(len(normalized) == len(names), "IDENTIFIER_CASE_COLLISION")
    return normalized


def table_set_self_test():
    expected = {"resource", "SPRING_SESSION", "SPRING_SESSION_ATTRIBUTES"}
    actual = {"resource", "spring_session", "spring_session_attributes"}
    require(normalized_names(expected, 1) == normalized_names(actual, 1),
            "SELF_TEST_WINDOWS_CASE_EQUIVALENCE")
    require(normalized_names(expected, 0) != normalized_names(actual, 0),
            "SELF_TEST_CASE_SENSITIVE_MISMATCH")
    require(normalized_names(expected, 1) != normalized_names(actual - {"resource"}, 1),
            "SELF_TEST_MISSING_TABLE_NOT_DETECTED")
    require(normalized_names(expected, 1) != normalized_names(actual | {"extra"}, 1),
            "SELF_TEST_EXTRA_TABLE_NOT_DETECTED")
    try:
        normalized_names({"resource", "RESOURCE"}, 1)
    except Stop as exc:
        require(str(exc) == "IDENTIFIER_CASE_COLLISION", "SELF_TEST_COLLISION_REASON")
    else:
        raise Stop("SELF_TEST_COLLISION_NOT_DETECTED")
    print("TABLE_CASE_SELF_TEST=PASS", flush=True)


def marker_self_test():
    """Pure fictional regression: non-UTF8 bytes, exact markers, negative cases."""
    names = CORE | {"fixture_" + str(i) for i in range(12)}
    header = b"USE \x60fixture_db\x60;\n"
    ddl = b"".join(b"CREATE TABLE \x60" + n.encode("ascii") +
                   b"\x60 (id INT);\n" for n in sorted(names))
    fixture = header + ddl + b"INSERT INTO \x60fixture_0\x60 VALUES ('\xff\x80');\n"
    before = hashlib.sha256(fixture).digest()
    try:
        fixture.decode("utf-8")
    except UnicodeDecodeError:
        pass
    else:
        raise Stop("SELF_TEST_OLD_FAILURE_NOT_REPRODUCED")
    actual, schema, creates = dump_markers(fixture)
    require(actual == names and schema == "fixture_db" and not creates
            and hashlib.sha256(fixture).digest() == before, "SELF_TEST_BINARY_MARKERS")
    for bad, expected in (
        (fixture + b"CREATE TABLE \x60fixture_0\x60 (id INT);\n", "DUMP_TABLE_MARKERS"),
        (fixture + b"USE \x60other_db\x60;\n", "MULTIPLE_DUMP_SCHEMAS"),
        (fixture.replace(header, b"USE \x60mysql\x60;\n", 1), "SYSTEM_SCHEMA_REFUSED"),
    ):
        try:
            dump_markers(bad)
        except Stop as exc:
            require(str(exc) == expected, "SELF_TEST_WRONG_REFUSAL")
        else:
            raise Stop("SELF_TEST_REFUSAL_MISSING")
    print("BINARY_MARKER_SELF_TEST=PASS", flush=True)


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backup", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--bytes", required=True, type=int)
    parser.add_argument("--confirm-private-isolated-restore", action="store_true")
    a = parser.parse_args()
    require(os.name == "nt", "WINDOWS_REQUIRED")
    require(a.confirm_private_isolated_restore, "EXPLICIT_CONFIRMATION_REQUIRED")
    require(0 < a.bytes <= CAP, "COMPRESSED_SIZE_LIMIT")
    backup = a.backup.resolve(strict=True)
    require(backup.is_file() and backup.stat().st_size == a.bytes, "BACKUP_SIZE")
    raw = backup.read_bytes()
    require(len(raw) == a.bytes and
            hashlib.sha256(raw).hexdigest().lower() == a.sha256.lower(),
            "BACKUP_FINGERPRINT")
    with gzip.GzipFile(fileobj=io.BytesIO(raw)) as gz:
        dump = gz.read(CAP + 1)
    require(len(dump) <= CAP, "UNCOMPRESSED_SIZE_LIMIT")
    print("BACKUP_BYTES_VERIFIED=PASS", flush=True)
    marker_self_test()
    table_set_self_test()
    tables, schema, create = dump_markers(dump)
    require(normalized_names(tables, 1) == V7_TABLES, "DUMP_V7_TABLE_INVENTORY_MISMATCH")
    print("DUMP_MARKER_PREFLIGHT=PASS", flush=True)
    home = Path(r"C:\Program Files\MySQL\MySQL Server 8.0").resolve(strict=True)
    mysqld, mysql = home / "bin/mysqld.exe", home / "bin/mysql.exe"
    require(mysqld.is_file() and mysql.is_file(), "MYSQL_BINARIES")
    sys32 = Path(os.environ["SystemRoot"]) / "System32"
    netstat, icacls, whoami = [sys32 / x for x in ("netstat.exe", "icacls.exe", "whoami.exe")]
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(
        ("MYSQL", "EXT_", "CPX_", "SPRING_", "C1_"))}
    flags = subprocess.CREATE_NO_WINDOW

    def call(args, *, data=None, timeout=30):
        return subprocess.run([str(x) for x in args], input=data,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              env=env, timeout=timeout, creationflags=flags)

    for exe in (mysqld, mysql):
        p = call([exe, "--no-defaults", "--version"])
        require(p.returncode == 0 and b"Ver 8.0.46 " in p.stdout, "MYSQL_VERSION_MISMATCH")
    print("BACKUP_AND_VERSION_PRECHECK=PASS", flush=True)
    sid_result = call([whoami, "/user", "/fo", "csv", "/nh"])
    require(sid_result.returncode == 0, "OWNER_SID_LOOKUP")
    sid = next(csv.reader(sid_result.stdout.decode(errors="replace").splitlines()))[1].strip()
    require(re.fullmatch(r"S-1-[0-9-]+", sid) is not None, "OWNER_SID_FORMAT")
    # No cloud folder, repo or existing data directory is selected by the script.
    parent = Path(os.environ["LOCALAPPDATA"]).resolve(strict=True)
    # A failed earlier run may have a live child or private files. Never bypass this.
    require(not any(parent.glob("OrgResourcePrivateRecovery-*")), "PRIOR_RECOVERY_WORKSPACE_PRESENT")
    work = Path(tempfile.mkdtemp(prefix="OrgResourcePrivateRecovery-", dir=parent))
    data_dir = work / "data"
    server = None
    log = None
    port = None
    control_file = None
    loader_file = None
    success = False
    graceful = False
    stage = "WORKSPACE_ACL"
    try:
        acl = call([icacls, work, "/inheritance:r", "/grant:r",
                    "*" + sid + ":(OI)(CI)F", "*S-1-5-18:(OI)(CI)F"])
        require(acl.returncode == 0, "WORKSPACE_ACL")
        env["MYSQL_TEST_LOGIN_FILE"] = str(work / "no-login.cnf")
        require(not (work / "no-login.cnf").exists(), "LOGIN_FILE_PRESENT")

        def listeners():
            p = call([netstat, "-ano"], timeout=10)
            require(p.returncode == 0, "LISTENER_INSPECTION_FAILED")
            return [(parts[1], int(parts[4])) for line in p.stdout.decode(errors="replace").splitlines()
                    if len(parts := line.split()) == 5 and parts[0].upper() == "TCP"
                    and parts[2] in ("0.0.0.0:0", "[::]:0") and parts[4].isdigit()]

        def on_port(entries):
            return [(addr, pid) for addr, pid in entries if addr.rsplit(":", 1)[-1] == str(port)]

        def owned():
            require(server is not None and server.poll() is None, "OWNED_PROCESS_NOT_RUNNING")
            entries = listeners()
            expected = [("127.0.0.1:" + str(port), server.pid)]
            actual = on_port(entries)
            if actual != expected:
                print("RECOVERY_EXPECTED_PID=" + str(server.pid), flush=True)
                print("RECOVERY_PORT=" + str(port), flush=True)
                print("RECOVERY_LISTENER_PIDS=" + ",".join(str(pid) for _, pid in actual), flush=True)
            require(actual == expected, "PORT_PID_MISMATCH")
            require([(addr, pid) for addr, pid in entries if pid == server.pid] ==
                    [("127.0.0.1:" + str(port), server.pid)], "UNEXPECTED_SERVER_LISTENER")

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        require(not on_port(listeners()), "PORT_ALREADY_IN_USE")
        stage = "INITIALIZE_NEW_DATADIR"
        require(not data_dir.exists(), "DATADIR_EXISTS")
        base = [mysqld, "--no-defaults", "--basedir=" + str(home),
                "--datadir=" + str(data_dir), "--console"]
        init = call(base + ["--initialize-insecure"], timeout=180)
        require(init.returncode == 0 and (data_dir / "auto.cnf").is_file(), "INITIALIZATION_FAILED")
        uuid_match = re.search(r"(?im)^server-uuid\s*=\s*([0-9a-f-]{36})\s*$",
                               (data_dir / "auto.cnf").read_text(encoding="ascii"))
        require(uuid_match is not None, "NEW_SERVER_UUID_MISSING")
        server_uuid = uuid_match.group(1).lower()
        stage = "PRIVATE_CREDENTIALS"
        root_pw, control_pw, loader_pw = (secrets.token_hex(32) for _ in range(3))
        init_file = work / "startup.sql"
        statements = [
            "ALTER USER 'root'@'localhost' IDENTIFIED BY '" + root_pw + "';",
            "CREATE USER 'recovery_control'@'127.0.0.1' IDENTIFIED BY '" + control_pw + "';",
            "CREATE USER 'recovery_loader'@'127.0.0.1' IDENTIFIED BY '" + loader_pw + "';",
            "GRANT SHUTDOWN ON *.* TO 'recovery_control'@'127.0.0.1';",
        ]
        if not create:
            statements.append("CREATE DATABASE " + ident(schema) + " CHARACTER SET utf8mb4;")
        statements.append("GRANT ALL PRIVILEGES ON " + ident(schema) +
                          ".* TO 'recovery_loader'@'127.0.0.1';")
        init_file.write_text("\n".join(statements) + "\n", encoding="ascii")
        control_file, loader_file = work / "control.cnf", work / "loader.cnf"
        for file, username, pw in ((control_file, "recovery_control", control_pw),
                                   (loader_file, "recovery_loader", loader_pw)):
            file.write_text("[client]\nuser=" + username + "\npassword=" + pw + "\n",
                            encoding="ascii")

        def client(file, statement, select_schema=False, timeout=30):
            owned()
            args = [mysql, "--defaults-file=" + str(file),
                    "--protocol=TCP", "--host=127.0.0.1", "--port=" + str(port),
                    "--ssl-mode=REQUIRED", "--connect-timeout=3", "--skip-reconnect",
                    "--batch", "--raw", "--skip-column-names", "--binary-mode",
                    "--local-infile=0", "--default-character-set=utf8mb4"]
            if select_schema:
                args.append("--database=" + schema)
            return call(args, data=statement, timeout=timeout)

        def query(statement):
            p = client(loader_file, statement.encode("utf-8"), select_schema=True)
            require(p.returncode == 0, "RECOVERY_QUERY_FAILED")
            return p.stdout.decode("utf-8", errors="strict").splitlines()

        stage = "START_OWNED_SERVER"
        require(not on_port(listeners()), "PORT_ALREADY_IN_USE")
        log = (work / "server.log").open("xb")
        server = subprocess.Popen([str(x) for x in base + [
            "--no-monitor", "--port=" + str(port), "--bind-address=127.0.0.1", "--mysqlx=OFF",
            "--named-pipe=OFF", "--shared-memory=OFF", "--skip-name-resolve",
            "--pid-file=" + str(work / "server.pid"),
            "--init-file=" + str(init_file), "--skip-log-bin",
            "--local-infile=OFF", "--secure-file-priv=NULL", "--event-scheduler=OFF",
            "--partial-revokes=ON", "--max-connections=8", "--innodb-buffer-pool-size=64M"]],
            cwd=work, env=env, stdin=subprocess.DEVNULL, stdout=log,
            stderr=subprocess.STDOUT, creationflags=flags)
        deadline = time.monotonic() + 120
        while not on_port(listeners()):
            require(server.poll() is None and time.monotonic() < deadline, "SERVER_START_FAILED")
            time.sleep(0.3)
        owned()
        stage = "VERIFY_OWNED_SERVER_IDENTITY"
        p = client(control_file, b"SELECT @@server_uuid, @@datadir, @@port, VERSION(), "
                   b"@@bind_address, @@global.local_infile, @@global.event_scheduler, "
                   b"@@global.partial_revokes, @@lower_case_table_names;")
        require(p.returncode == 0, "SERVER_AUTH_OR_IDENTITY_FAILED")
        fields = p.stdout.decode("utf-8").strip().split("\t")
        require(len(fields) == 9 and fields[0].lower() == server_uuid
                and Path(fields[1]).resolve() == data_dir.resolve()
                and fields[2] == str(port) and fields[3] == "8.0.46"
                and fields[4] == "127.0.0.1" and fields[5] == "0"
                and fields[6] == "OFF" and fields[7] == "1", "SERVER_IDENTITY_MISMATCH")
        require(fields[8] == "1", "UNEXPECTED_WINDOWS_IDENTIFIER_CASE_MODE")
        case_mode = int(fields[8])
        print("LOWER_CASE_TABLE_NAMES=" + fields[8], flush=True)
        init_file.unlink()
        print("OWNED_LOOPBACK_IDENTITY=PASS", flush=True)
        stage = "VERIFY_RESTORE_ACCOUNT"
        # A conventional dump that creates its database must initially connect without a schema.
        p = client(loader_file, b"SELECT CURRENT_USER();")
        require(p.returncode == 0 and p.stdout.decode().strip() ==
                "recovery_loader@127.0.0.1", "RESTORE_ACCOUNT_MISMATCH")
        p = client(loader_file, b"SELECT COUNT(*) FROM mysql.user;")
        require(p.returncode != 0 and re.search(rb"ERROR (?:1044|1142)\b", p.stderr),
                "RESTORE_ACCOUNT_GLOBAL_READ_NOT_REFUSED")
        print("RESTORE_ACCOUNT_GLOBAL_READ_REFUSED=PASS", flush=True)
        stage = "RESTORE_PRIVATE_DUMP"
        p = client(loader_file, dump, select_schema=not create, timeout=120)
        if p.returncode != 0:
            code = re.search(rb"\bERROR ([0-9]{3,5})\b", p.stderr)
            print("MYSQL_ERROR_CODE=" + (code.group(1).decode() if code else "UNKNOWN"))
        require(p.returncode == 0, "DUMP_IMPORT_FAILED")
        print("SQL_IMPORT=PASS", flush=True)
        stage = "SCHEMA_AND_FLYWAY"
        restored = set(query("SELECT table_name FROM information_schema.tables "
                             "WHERE table_schema=DATABASE() AND table_type='BASE TABLE';"))
        expected_names = normalized_names(tables, case_mode)
        actual_names = normalized_names(restored, case_mode)
        print("RAW_TABLE_SET_MATCH=" + ("YES" if restored == tables else "NO"))
        print("RESTORED_TABLE_COUNT_OBSERVED=" + str(len(restored)))
        print("MISSING_EXPECTED_TABLES=" + ",".join(sorted(expected_names - actual_names)))
        print("UNEXPECTED_TABLE_COUNT=" + str(len(actual_names - expected_names)))
        require(actual_names == expected_names == V7_TABLES and len(restored) == 18,
                "RESTORED_TABLE_SET_MISMATCH")
        # Continue using actual server-returned identifiers, not invented aliases.
        tables = restored
        print("WINDOWS_IDENTIFIER_TABLE_SET_MATCH=PASS", flush=True)
        require(query("SELECT COUNT(*) FROM information_schema.tables WHERE "
                      "table_schema=DATABASE() AND table_type<>'BASE TABLE';") == ["0"],
                "UNEXPECTED_NONBASE_OBJECT")
        history = [row.split("\t") for row in query(
            "SELECT version, success, checksum FROM flyway_schema_history ORDER BY installed_rank;")]
        require(len(history) == 7 and all(len(row) == 3 for row in history)
                and [row[0] for row in history] == list(map(str, range(1, 8)))
                and all(row[1] == "1" and re.fullmatch(r"-?[0-9]+", row[2]) for row in history),
                "FLYWAY_HISTORY_NOT_SUCCESSFUL_V1_TO_V7")
        print("TABLE_SET_MATCH=PASS")
        print("RESTORED_TABLE_COUNT=18")
        print("FLYWAY_VERSIONS=1,2,3,4,5,6,7")
        print("FLYWAY_SUCCESS_COUNT=7")
        print("FLYWAY_CHECKSUMS=" + ",".join(row[2] for row in history))
        stage = "TABLE_AND_ROW_CHECKS"
        counts = {}
        for name in sorted(tables):
            count = query("SELECT COUNT(*) FROM " + ident(name) + ";")
            require(len(count) == 1 and count[0].isdigit(), "ROW_COUNT_INVALID")
            counts[name] = int(count[0])
            result = [row.split("\t") for row in query("CHECK TABLE " + ident(name) + ";")]
            require(bool(result) and all(len(row) == 4 for row in result)
                    and all(row[2].lower() == "status" and row[3] == "OK" for row in result),
                    "CHECK_TABLE_FAILED")
        print("TABLE_CHECKS_PASSED=18")
        print("TOTAL_RESTORED_ROWS=" + str(sum(counts.values())))
        print("NONEMPTY_TABLE_COUNT=" + str(sum(n > 0 for n in counts.values())))
        for name in sorted(CORE - {"flyway_schema_history"}):
            print("CORE_ROW_COUNT_" + name.upper() + "=" + str(counts[name]))
        stage = "FOREIGN_KEY_CONSISTENCY"
        fk_rows = query("SELECT table_name, constraint_name, column_name, referenced_table_schema,"
                        " referenced_table_name, referenced_column_name FROM information_schema.key_column_usage "
                        "WHERE table_schema=DATABASE() AND referenced_table_name IS NOT NULL "
                        "ORDER BY table_name, constraint_name, ordinal_position;")
        groups = {}
        for row in fk_rows:
            values = row.split("\t")
            require(len(values) == 6, "FK_METADATA_INVALID")
            child, constraint, col, ref_schema, parent_name, ref_col = values
            require(ref_schema.lower() == schema.lower() and child in tables and parent_name in tables,
                    "EXTERNAL_FK_REFUSED")
            groups.setdefault((child, constraint, parent_name), []).append((col, ref_col))
        for (child, _, parent_name), pairs in groups.items():
            nonnull = " AND ".join("c." + ident(col) + " IS NOT NULL" for col, _ in pairs)
            equal = " AND ".join("p." + ident(ref_col) + " = c." + ident(col) for col, ref_col in pairs)
            orphan = query("SELECT COUNT(*) FROM " + ident(child) + " c WHERE " + nonnull +
                           " AND NOT EXISTS (SELECT 1 FROM " + ident(parent_name) + " p WHERE " +
                           equal + ");")
            require(orphan == ["0"], "FOREIGN_KEY_ORPHANS")
        print("FOREIGN_KEYS_CHECKED=" + str(len(groups)))
        print("FOREIGN_KEY_ORPHANS=0")
        success = True
    except Stop as exc:
        print("STOP_STAGE=" + stage)
        print("STOP_REASON=" + str(exc))
    except Exception as exc:
        # Do not print exception messages, SQL, credentials or paths.
        print("STOP_STAGE=" + stage)
        print("STOP_EXCEPTION_TYPE=" + type(exc).__name__)
    finally:
        if server is not None:
            if server.poll() is None:
                try:
                    # No SQL on cleanup unless the owned listener still matches.
                    p = client(control_file, b"SHUTDOWN;", timeout=20)
                    if p.returncode == 0:
                        server.wait(timeout=30)
                        graceful = server.returncode == 0
                except Exception:
                    pass
            if server.poll() is None:
                # Popen retains the handle of this process; never kill by name or arbitrary PID.
                server.terminate()
                try:
                    server.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait(timeout=20)
            # This is the direct Popen process only; port and workspace checks follow.
            print("OWNED_SERVER_STOPPED=" + ("PASS" if server.poll() is not None else "FAIL"))
            print("GRACEFUL_SHUTDOWN=" + ("PASS" if graceful else "NOT_PROVEN"))
        if log is not None:
            log.close()
        try:
            require(server is None or server.poll() is not None, "OWNED_PROCESS_STILL_RUNNING")
            if port is not None:
                require(not on_port(listeners()), "RECOVERY_PORT_NOT_CLEAR")
            require(work.parent.resolve() == parent and
                    work.name.startswith("OrgResourcePrivateRecovery-") and not work.is_symlink()
                    and not work.is_junction(),
                    "CLEANUP_PATH_MISMATCH")
            shutil.rmtree(work)
            cleaned = not work.exists()
        except Stop as exc:
            cleaned = False
            print("CLEANUP_STOP_REASON=" + str(exc))
        except Exception as exc:
            cleaned = False
            print("CLEANUP_EXCEPTION_TYPE=" + type(exc).__name__)
        if not cleaned:
            print("RETAINED_WORKSPACE_NAME=" + work.name)
        print("WORKSPACE_REMOVED=" + ("PASS" if cleaned else "FAIL"))
    passed = success and graceful and cleaned
    print("RECOVERY_RESULT=" + ("PASS_BOUNDED" if passed else "NOT_ACCEPTED"))
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        sys.exit(run())
    except Stop as exc:
        print("STOP_REASON=" + str(exc))
        sys.exit(1)
    except Exception as exc:
        print("STOP_EXCEPTION_TYPE=" + type(exc).__name__)
        sys.exit(1)
