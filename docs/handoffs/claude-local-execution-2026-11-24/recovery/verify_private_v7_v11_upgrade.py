"""Owner-authorized isolated PRIVATE Windows MySQL 8.0.46 V7 -> V11 clone rehearsal.
Derived from verified recovery runner 6bb5ecac; no changes to product or fictional CLI.
Native upgrade execution NOT_RUN. Never use existing/shared/hosted databases.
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
import zipfile

Q = chr(96)
IDENT = re.compile(r"[A-Za-z0-9_]{1,64}\Z")
CORE = {"department", "project", "resource", "resource_requirement",
        "allocation", "flyway_schema_history"}
V7_TABLES = CORE | {"organization", "user_account", "local_credential",
    "account_recovery_code", "membership", "invitation", "ownership_transfer",
    "idempotency_key", "spring_session", "spring_session_attributes", "audit_event", "stock_movement"}
CAP = 32 * 1024 * 1024
# Exact product 2ea228ab2218d13c58db87e403297fc739f96437, Report240.
JAR_SHA256 = {
    "8fb01003572286f3f3c4cc73923840f82a105793e9f048d9418039de950f08f6",
    "4318ae26cc8a13a305c9492fe71529b7d043d411dd91f411f0acfa1597c5059c",
}
MIGRATIONS = (
    ("migration/V1__extended_c1_baseline.sql", "22b1e0f589ab05d2b0721e5de39bb29b371a2382", 487101009),
    ("migration/V2__spring_session_jdbc_mysql.sql", "4dd537e2bcfb22898fb144860cb5881afe904790", 1612800101),
    ("migration/V3__atomic_inventory_ledger.sql", "37ce7fffc3a2a5aae6556aec22f5c8f7755b363c", 333923465),
    ("migration/V4__c3_contact_images_and_reminders.sql", "56d09c0c7f46a23d0d29f8fd5eb236548e86f29d", -624773265),
    ("migration/V5__c4_reminder_dispatch_boundary.sql", "ff9f7330de52b7f6aba6f4f21c29382896eeb5a5", -1988611187),
    ("migration/V6__c8_project_leads_and_linked_borrowers.sql", "187e5aeff4481d250db9e45f6f7d7cb685e683d4", 1805794784),
    ("migration/V7__c8_local_demo_provenance.sql", "7072ea7d77a7d8d4f03b790e5516e4f7fd470cb0", -437190484),
    ("cpx-migration/V8__catalog_and_department_affiliation.sql", "62ac313d9cdb820acd668f3dee28ef4093cc43f6", -95515825),
    ("cpx-migration/V9__self_request_identity.sql", "7256334a5409fc380113cc2b5fff43cb2f0c99c8", -2087600430),
    ("cpx-migration/V10__durable_resource_import.sql", "6433963f56e6830f42fe251bcde81bf99109ff29", 290369751),
    ("cpx-migration/V11__repeatable_stock_settlements.sql", "d17a516535ffdc9d565a5d69aa58dbddffcd6d24", -23050668),
)
V11_TABLES = V7_TABLES | {"project_request_member", "cpx_resource_import"}

JAVA_SOURCE = r"""import java.nio.file.Path;
import java.sql.DriverManager;
import java.util.Arrays;
import java.util.Map;
import org.flywaydb.core.Flyway;

class PrivateCloneMigration {
    static void require(boolean ok) {
        if (!ok) throw new IllegalStateException("Private clone guard failed");
    }
    public static void main(String[] args) throws Exception {
        require(args.length == 1 && (args[0].equals("migrate") || args[0].equals("validate")));
        Map<String,String> e = System.getenv();
        String schema = e.get("PRIVATE_UPGRADE_SCHEMA");
        String port = e.get("PRIVATE_UPGRADE_PORT");
        require(schema != null && schema.matches("[a-z0-9_]{1,64}"));
        require(port != null && port.matches("[1-9][0-9]{0,4}") && Integer.parseInt(port) <= 65535);
        require(("UPGRADE PRIVATE ISOLATED " + schema).equals(e.get("PRIVATE_UPGRADE_CONFIRM")));
        String url = "jdbc:mysql://127.0.0.1:" + port + "/" + schema + "?sslMode=REQUIRED&connectTimeout=3000&socketTimeout=120000";
        String user = "recovery_migrator";
        String password = e.get("PRIVATE_UPGRADE_PASSWORD");
        require(password != null && password.matches("[a-f0-9]{64}"));
        try (var c = DriverManager.getConnection(url,user,password);
             var st = c.createStatement();
             var rs = st.executeQuery("SELECT DATABASE(),@@server_uuid,@@datadir,@@port,VERSION(),CURRENT_USER(),@@lower_case_table_names,@@bind_address")) {
            require(rs.next() && schema.equals(rs.getString(1))
                && e.get("PRIVATE_UPGRADE_UUID").equalsIgnoreCase(rs.getString(2))
                && Path.of(rs.getString(3)).toRealPath().equals(Path.of(e.get("PRIVATE_UPGRADE_DATADIR")).toRealPath())
                && port.equals(rs.getString(4)) && "8.0.46".equals(rs.getString(5))
                && "recovery_migrator@127.0.0.1".equals(rs.getString(6))
                && rs.getInt(7)==1 && "127.0.0.1".equals(rs.getString(8)));
        }
        // Load only the two exact, verified migration directories. Never start the app.
        Flyway f = Flyway.configure().locations(
            "filesystem:" + e.get("PRIVATE_UPGRADE_MIGRATION_DIR"),
            "filesystem:" + e.get("PRIVATE_UPGRADE_CPX_DIR"))
            .dataSource(url,user,password).schemas(schema).createSchemas(false)
            .cleanDisabled(true).load();
        if (args[0].equals("migrate")) {
            require(f.info().current() != null && "7".equals(f.info().current().getVersion().getVersion()));
            require(Arrays.equals(Arrays.stream(f.info().pending())
                .map(m -> m.getVersion().getVersion()).toArray(String[]::new),new String[]{"8","9","10","11"}));
            f.migrate();
        }
        f.validate();
        require(f.info().current() != null && "11".equals(f.info().current().getVersion().getVersion()));
        require(f.info().pending().length == 0);
        System.out.println("PRIVATE_FLYWAY_" + args[0].toUpperCase(java.util.Locale.ROOT) + "=PASS");
    }
}
"""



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



def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\x00" + raw).hexdigest()


def verify_jar(jar):
    require(jar.is_file(), "PACKAGED_JAR_MISSING")
    with jar.open("rb") as src:
        require(hashlib.file_digest(src, "sha256").hexdigest() in JAR_SHA256, "PACKAGED_JAR_HASH_MISMATCH")
    with zipfile.ZipFile(jar) as z:
        entries = [n for n in z.namelist() if n.startswith("BOOT-INF/classes/db/") and n.endswith(".sql")]
        expected = {"BOOT-INF/classes/db/" + p for p, _, _ in MIGRATIONS}
        require(len(entries) == len(expected) and set(entries) == expected, "PACKAGED_MIGRATION_INVENTORY")
        for p, blob, _ in MIGRATIONS:
            require(git_blob(z.read("BOOT-INF/classes/db/" + p)) == blob, "PACKAGED_MIGRATION_BLOB_MISMATCH")
    print("EXACT_PACKAGED_JAR_AND_11_MIGRATION_BLOBS=PASS", flush=True)


def unpack_jar(jar, work):
    # Copy only into the owned ACL-restricted workspace, then use the pinned copy.
    pinned = work / "pinned-product.jar"
    shutil.copyfile(jar, pinned)
    verify_jar(pinned)
    jar = pinned
    lib = work / "lib"
    lib.mkdir()
    root = work / "db"
    with zipfile.ZipFile(jar) as z:
        libs = [n for n in z.namelist() if re.fullmatch(r"BOOT-INF/lib/[A-Za-z0-9_.+-]+\.jar", n)]
        require(len(libs) == len(set(libs)) and 0 < len(libs) < 250, "PACKAGED_LIB_INVENTORY")
        require(any("flyway-core-" in n for n in libs) and any("flyway-mysql-" in n for n in libs)
                and any("mysql-connector-j-" in n for n in libs), "PACKAGED_FLYWAY_LIBS")
        require(sum(z.getinfo(n).file_size for n in libs) < 300 * 1024 * 1024, "PACKAGED_LIB_SIZE_LIMIT")
        for n in libs:
            (lib / n.rsplit("/",1)[1]).write_bytes(z.read(n))
        for p, blob, _ in MIGRATIONS:
            raw = z.read("BOOT-INF/classes/db/" + p)
            require(git_blob(raw) == blob, "PACKAGED_MIGRATION_BLOB_MISMATCH")
            dest = root / p
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(raw)
    source = work / "PrivateCloneMigration.java"
    source.write_text(JAVA_SOURCE, encoding="utf-8")
    return lib, root, source


def history_check(query, n):
    history = [row.split("\t") for row in query(
        "SELECT installed_rank,version,success,checksum FROM flyway_schema_history ORDER BY installed_rank;")]
    require(history == [[str(i+1), str(i+1), "1", str(MIGRATIONS[i][2])] for i in range(n)],
            "FLYWAY_EXACT_HISTORY_MISMATCH")


def column_inventory(query, names):
    result = {name: [] for name in names}
    for row in query("SELECT table_name,column_name FROM information_schema.columns "
                     "WHERE table_schema=DATABASE() ORDER BY table_name,ordinal_position;"):
        parts = row.split("\t")
        require(len(parts) == 2 and parts[0] in result, "COLUMN_INVENTORY_MISMATCH")
        ident(parts[1])
        result[parts[0]].append(parts[1])
    require(all(result.values()), "EMPTY_COLUMN_INVENTORY")
    return result


def row_snapshot(query, columns):
    # Exact original-column multiset; NULL has a distinct prefix; values never leave local memory.
    result = {}
    for table, cols in sorted(columns.items()):
        parts = ["IF(" + ident(c) + " IS NULL,'N',CONCAT('V',HEX(CAST(" +
                 ident(c) + " AS BINARY))))" for c in cols]
        sql = "SELECT CONCAT_WS(':'," + ",".join(parts) + ") FROM " + ident(table)
        if table == "flyway_schema_history":
            sql += " WHERE installed_rank<=7"
        rows = sorted(query(sql + ";"))
        digest = hashlib.sha256()
        for row in rows:
            digest.update(row.encode("ascii") + b"\n")
        result[table] = (len(rows), digest.hexdigest())
    return result


def preservation_self_test():
    cols = {"fictional": ["a", "b"]}
    left = row_snapshot(lambda _: ["V41:N", "N:V"], cols)
    reordered = row_snapshot(lambda _: ["N:V", "V41:N"], cols)
    changed = row_snapshot(lambda _: ["N:V", "V42:N"], cols)
    null_changed = row_snapshot(lambda _: ["V:V", "V41:N"], cols)
    duplicate = row_snapshot(lambda _: ["V41:N", "N:V", "N:V"], cols)
    require(left == reordered and left != changed and left != null_changed and left != duplicate,
            "PRESERVATION_SELF_TEST_FAILED")
    require(git_blob(b"test\n") == "9daeafb9864cf43055ae93beb0afd6c7d144bfa4", "GIT_BLOB_SELF_TEST_FAILED")
    print("PRESERVATION_SELF_TEST=PASS", flush=True)


def foreign_keys(query, tables, schema):
    groups = {}
    for row in query("SELECT table_name,constraint_name,column_name,referenced_table_schema,"
                     "referenced_table_name,referenced_column_name FROM information_schema.key_column_usage "
                     "WHERE table_schema=DATABASE() AND referenced_table_name IS NOT NULL "
                     "ORDER BY table_name,constraint_name,ordinal_position;"):
        values = row.split("\t")
        require(len(values)==6, "FK_METADATA_INVALID")
        child, constraint, col, ref_schema, parent, ref_col = values
        require(ref_schema.lower()==schema.lower() and child in tables and parent in tables,
                "EXTERNAL_FK_REFUSED")
        groups.setdefault((child,constraint,parent), []).append((col,ref_col))
    for (child,_,parent), pairs in groups.items():
        nonnull = " AND ".join("c."+ident(c)+" IS NOT NULL" for c,_ in pairs)
        equal = " AND ".join("p."+ident(p)+" = c."+ident(c) for c,p in pairs)
        require(query("SELECT COUNT(*) FROM "+ident(child)+" c WHERE "+nonnull+
                      " AND NOT EXISTS (SELECT 1 FROM "+ident(parent)+" p WHERE "+equal+");")==["0"],
                "FOREIGN_KEY_ORPHANS")
    return groups


def schema_v11_checks(query, original_columns, before_fk, schema):
    tables = set(query("SELECT table_name FROM information_schema.tables WHERE table_schema=DATABASE() AND table_type='BASE TABLE';"))
    require(tables == V11_TABLES, "V11_TABLE_INVENTORY")
    require(query("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE() AND table_type<>'BASE TABLE';")==["0"],
            "V11_NONBASE_OBJECT")
    history_check(query, 11)
    columns = column_inventory(query, tables)
    additions = {"membership": {"primary_department_id"}, "resource": {"steward_department_id","unit_label","category","location_label","description","archived_at"},
                 "allocation":{"self_request_operation_id"}, "stock_movement":{"singleton_kind"}}
    for table, cols in original_columns.items():
        require(set(columns[table]) == set(cols) | additions.get(table,set()), "V11_COLUMN_INVENTORY")
    require(set(columns["project_request_member"]) == {"org_id","project_id","membership_id"}, "V8_NEW_COLUMNS")
    require(set(columns["cpx_resource_import"]) == {"org_id","operation_public_id","actor_user_id","key_hash","normalized_digest","format_version","created_count","resource_public_ids","created_at"}, "V10_NEW_COLUMNS")
    for table, cols in additions.items():
        if table == "stock_movement":
            require(query("SELECT COUNT(*) FROM stock_movement WHERE NOT (singleton_kind <=> CASE WHEN kind IN ('INITIAL','RECEIPT','ADJUST','ISSUE','RETURN','CONSUME') THEN kind ELSE NULL END);")==["0"], "V11_SINGLETON_VALUE")
        else:
            require(query("SELECT COUNT(*) FROM "+ident(table)+" WHERE "+" OR ".join(ident(c)+" IS NOT NULL" for c in sorted(cols))+";")==["0"], "NEW_NULLABLE_COLUMNS_CHANGED")
    for t in V11_TABLES - V7_TABLES:
        require(query("SELECT COUNT(*) FROM "+ident(t)+";")==["0"], "NEW_TABLE_NOT_EMPTY")
    fk = foreign_keys(query, tables, schema)
    require(all(fk.get(k)==v for k,v in before_fk.items()), "ORIGINAL_FK_CHANGED")
    expected_new = {
        ("membership","fk_membership_home_department","department"): [("primary_department_id","id"),("org_id","organization_id")],
        ("resource","fk_resource_steward_department","department"): [("steward_department_id","id"),("organization_id","organization_id")],
        ("project_request_member","fk_project_request_project","project"): [("project_id","id"),("org_id","organization_id")],
        ("project_request_member","fk_project_request_membership","membership"): [("org_id","org_id"),("membership_id","id")],
        ("cpx_resource_import","fk_cpx_import_actor","membership"): [("org_id","org_id"),("actor_user_id","user_id")],
    }
    require({k:v for k,v in fk.items() if k not in before_fk}==expected_new and len(fk)==35,
            "V11_NEW_FK_SET")
    expected_index = {
        ("allocation","uk_self_request_operation"): (0,["organization_id","self_request_operation_id"]),
        ("stock_movement","uk_stock_movement_singleton_kind"): (0,["organization_id","allocation_id","singleton_kind"]),
        ("cpx_resource_import","uk_cpx_import_actor_key"): (0,["org_id","actor_user_id","key_hash"]),
        ("project_request_member","PRIMARY"): (0,["org_id","project_id","membership_id"]),
    }
    for (table,index),(unique,cols) in expected_index.items():
        rows = query("SELECT non_unique,column_name FROM information_schema.statistics WHERE table_schema=DATABASE() AND table_name='"+table+"' AND index_name='"+index+"' ORDER BY seq_in_index;")
        require(rows == [str(unique)+"\t"+col for col in cols], "V11_INDEX_MISMATCH")
    require(query("SELECT COUNT(*) FROM information_schema.statistics WHERE table_schema=DATABASE() AND table_name='stock_movement' AND index_name='uk_stock_movement_allocation_kind';")==["0"], "OLD_LEDGER_INDEX_REMAINS")
    require(query("SELECT COUNT(*) FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='stock_movement' AND ((column_name='kind' AND column_type='varchar(24)' AND collation_name='ascii_bin') OR (column_name='singleton_kind' AND extra='STORED GENERATED'));")==["2"], "V11_LEDGER_COLUMN_METADATA")
    expected_checks = {("allocation","ck_allocation_status"),("stock_movement","ck_stock_movement_kind"),
                       ("stock_movement","ck_stock_movement_deltas"),("cpx_resource_import","ck_cpx_import_count"),
                       ("cpx_resource_import","ck_cpx_import_format"),("cpx_resource_import","ck_cpx_import_ids")}
    checks = {tuple(row.split("\t")) for row in query("SELECT table_name,constraint_name FROM information_schema.table_constraints WHERE constraint_schema=DATABASE() AND constraint_type='CHECK' AND enforced='YES';")}
    require(expected_checks <= checks, "V11_CHECK_CONSTRAINTS")
    for table in sorted(tables):
        rows = [row.split("\t") for row in query("CHECK TABLE "+ident(table)+";")]
        require(bool(rows) and all(len(row)==4 and row[2].lower()=="status" and row[3]=="OK" for row in rows), "V11_CHECK_TABLE_FAILED")
    # Stock totals and issued bounds, not a substitute for all business-state invariants.
    require(query("SELECT COUNT(*) FROM resource r LEFT JOIN (SELECT organization_id,resource_id,SUM(delta_total) dt,SUM(delta_issued) di FROM stock_movement GROUP BY organization_id,resource_id) m ON m.organization_id=r.organization_id AND m.resource_id=r.id WHERE r.total_quantity<>COALESCE(m.dt,0) OR COALESCE(m.di,0)<0 OR COALESCE(m.di,0)>r.total_quantity;")==["0"], "STOCK_LEDGER_BALANCE_MISMATCH")
    print("V11_TABLES=20")
    print("V11_HISTORY_EXACT=PASS")
    print("V11_FOREIGN_KEYS_CHECKED="+str(len(fk)))
    print("V11_FOREIGN_KEY_ORPHANS=0")
    print("V11_TABLE_CHECKS_PASSED=20")
    print("V11_TARGETED_DDL_AND_STOCK_CHECKS=PASS")


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backup", required=True, type=Path)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--bytes", required=True, type=int)
    parser.add_argument("--jar", required=True, type=Path)
    parser.add_argument("--confirm-private-isolated-upgrade", action="store_true")
    a = parser.parse_args()
    require(os.name == "nt", "WINDOWS_REQUIRED")
    require(a.confirm_private_isolated_upgrade, "EXPLICIT_UPGRADE_CONFIRMATION_REQUIRED")
    jar = a.jar.resolve(strict=True)
    verify_jar(jar)
    java = shutil.which("java.exe")
    require(java is not None, "JAVA21_REQUIRED")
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
    preservation_self_test()
    tables, schema, create = dump_markers(dump)
    require(normalized_names(tables, 1) == V7_TABLES, "DUMP_V7_TABLE_INVENTORY_MISMATCH")
    print("DUMP_MARKER_PREFLIGHT=PASS", flush=True)
    home = Path(r"C:\Program Files\MySQL\MySQL Server 8.0").resolve(strict=True)
    mysqld, mysql = home / "bin/mysqld.exe", home / "bin/mysql.exe"
    require(mysqld.is_file() and mysql.is_file(), "MYSQL_BINARIES")
    sys32 = Path(os.environ["SystemRoot"]) / "System32"
    netstat, icacls, whoami = [sys32 / x for x in ("netstat.exe", "icacls.exe", "whoami.exe")]
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(
        ("MYSQL", "EXT_", "CPX_", "SPRING_", "C1_", "PRIVATE_UPGRADE_", "FLYWAY_", "JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS"))}
    flags = subprocess.CREATE_NO_WINDOW

    def call(args, *, data=None, timeout=30):
        return subprocess.run([str(x) for x in args], input=data,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              env=env, timeout=timeout, creationflags=flags)

    jv = call([java, "-version"])
    require(jv.returncode == 0 and re.search(rb'version "21(?:\.|")', jv.stderr), "JAVA21_REQUIRED")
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
        root_pw, control_pw, loader_pw, migration_pw = (secrets.token_hex(32) for _ in range(4))
        init_file = work / "startup.sql"
        statements = [
            "ALTER USER 'root'@'localhost' IDENTIFIED BY '" + root_pw + "';",
            "CREATE USER 'recovery_control'@'127.0.0.1' IDENTIFIED BY '" + control_pw + "';",
            "CREATE USER 'recovery_loader'@'127.0.0.1' IDENTIFIED BY '" + loader_pw + "';",
            "CREATE USER 'recovery_migrator'@'127.0.0.1' IDENTIFIED BY '" + migration_pw + "';",
            "GRANT SHUTDOWN ON *.* TO 'recovery_control'@'127.0.0.1';",
        ]
        if not create:
            statements.append("CREATE DATABASE " + ident(schema) + " CHARACTER SET utf8mb4;")
        statements.append("GRANT ALL PRIVILEGES ON " + ident(schema) +
                          ".* TO 'recovery_loader'@'127.0.0.1';")
        statements.append("GRANT ALL PRIVILEGES ON " + ident(schema) +
                          ".* TO 'recovery_migrator'@'127.0.0.1';")
        init_file.write_text("\n".join(statements) + "\n", encoding="ascii")
        control_file, loader_file = work / "control.cnf", work / "loader.cnf"
        migration_file = work / "migration.cnf"
        for file, username, pw in ((control_file, "recovery_control", control_pw),
                                   (loader_file, "recovery_loader", loader_pw),
                                   (migration_file, "recovery_migrator", migration_pw)):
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
            p = client(loader_file, ("SET time_zone='+00:00'; "+statement).encode("utf-8"), select_schema=True)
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
        stage = "PRIVATE_UPGRADE_BASELINE"
        history_check(query,7)
        schema = schema.lower()
        original_columns = column_inventory(query, V7_TABLES)
        before = row_snapshot(query, original_columns)
        before_fk = foreign_keys(query,V7_TABLES,schema)
        require(len(before_fk)==30, "V7_EXPECTED_FK_COUNT")
        grants = query("SHOW GRANTS FOR CURRENT_USER();")
        def migrator_grants():
            p = client(migration_file, b"SHOW GRANTS FOR CURRENT_USER();", select_schema=True)
            require(p.returncode==0, "MIGRATOR_GRANT_QUERY_FAILED")
            return p.stdout
        migration_grants = migrator_grants()
        p = client(migration_file, b"SELECT COUNT(*) FROM mysql.user;")
        require(p.returncode != 0 and re.search(rb"ERROR (?:1044|1142)\b", p.stderr),
                "MIGRATOR_GLOBAL_READ_NOT_REFUSED")
        print("MIGRATOR_GLOBAL_READ_REFUSED=PASS", flush=True)
        print("V7_BASELINE_CAPTURED=PASS", flush=True)
        stage = "EXTRACT_EXACT_FLYWAY_RUNTIME"
        lib, root, source = unpack_jar(jar,work)
        jenv = dict(env)
        jenv.update(PRIVATE_UPGRADE_SCHEMA=schema, PRIVATE_UPGRADE_PORT=str(port),
                    PRIVATE_UPGRADE_CONFIRM="UPGRADE PRIVATE ISOLATED "+schema,
                    PRIVATE_UPGRADE_UUID=server_uuid, PRIVATE_UPGRADE_DATADIR=str(data_dir),
                    PRIVATE_UPGRADE_PASSWORD=migration_pw,
                    PRIVATE_UPGRADE_MIGRATION_DIR=(root/"migration").as_posix(),
                    PRIVATE_UPGRADE_CPX_DIR=(root/"cpx-migration").as_posix())
        def flyway(action):
            owned()
            p = subprocess.run([java, "--class-path", str(lib/"*"), str(source), action],
                cwd=work, env=jenv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, timeout=180, creationflags=flags)
            marker = ("PRIVATE_FLYWAY_"+action.upper()+"=PASS").encode("ascii")
            if p.returncode!=0:
                print("JAVA_EXIT_CODE="+str(p.returncode), flush=True)
                # Only report recognized diagnostic classes, not exception text or SQL.
                for kind in (b"FlywayValidateException",b"FlywayMigrateException",b"FlywayException",
                             b"IllegalStateException",b"SQLException",b"SQLSyntaxErrorException",
                             b"ClassNotFoundException",b"NoClassDefFoundError"):
                    if kind in p.stderr or kind in p.stdout:
                        print("JAVA_DIAGNOSTIC_CLASS="+kind.decode("ascii"), flush=True)
                if b"compilation failed" in p.stderr:
                    print("JAVA_SOURCE_COMPILATION_FAILED", flush=True)
            require(p.returncode==0 and marker in p.stdout.splitlines(), "PRIVATE_FLYWAY_"+action.upper()+"_FAILED")
            print(marker.decode("ascii"), flush=True)
        stage = "PRIVATE_CLONE_FLYWAY_MIGRATE"
        flyway("migrate")
        stage = "PRIVATE_CLONE_V11_CHECKS"
        schema_v11_checks(query,original_columns,before_fk,schema)
        require(row_snapshot(query,original_columns)==before, "ORIGINAL_ROW_VALUES_CHANGED")
        require(query("SHOW GRANTS FOR CURRENT_USER();")==grants, "LOADER_GRANTS_CHANGED")
        print("ALL_18_ORIGINAL_TABLE_PROJECTIONS_PRESERVED=PASS", flush=True)
        require(migrator_grants()==migration_grants, "MIGRATOR_GRANTS_CHANGED")
        print("REHEARSAL_ACCOUNT_GRANTS_PRESERVED=PASS", flush=True)
        stage = "PRIVATE_CLONE_RESTART"
        p = client(control_file, b"SHUTDOWN;", timeout=20)
        require(p.returncode==0, "RESTART_SHUTDOWN_FAILED")
        server.wait(timeout=30)
        require(server.returncode==0 and not on_port(listeners()), "RESTART_PORT_NOT_CLEAR")
        log.close()
        log = (work/"restart.log").open("xb")
        require(not on_port(listeners()), "RESTART_PORT_OCCUPIED")
        server = subprocess.Popen([str(x) for x in base + [
            "--no-monitor", "--port="+str(port), "--bind-address=127.0.0.1", "--mysqlx=OFF",
            "--named-pipe=OFF", "--shared-memory=OFF", "--skip-name-resolve",
            "--pid-file="+str(work/"server.pid"), "--skip-log-bin", "--local-infile=OFF",
            "--secure-file-priv=NULL", "--event-scheduler=OFF", "--partial-revokes=ON",
            "--max-connections=8", "--innodb-buffer-pool-size=64M"]],
            cwd=work, env=env, stdin=subprocess.DEVNULL, stdout=log,
            stderr=subprocess.STDOUT, creationflags=flags)
        deadline = time.monotonic()+120
        while not on_port(listeners()):
            require(server.poll() is None and time.monotonic()<deadline, "RESTART_FAILED")
            time.sleep(.3)
        owned()
        p = client(control_file, b"SELECT @@server_uuid,@@datadir,@@port,VERSION(),@@bind_address,@@global.local_infile,@@global.event_scheduler,@@global.partial_revokes,@@lower_case_table_names;")
        require(p.returncode==0, "RESTART_IDENTITY_QUERY_FAILED")
        after_identity = p.stdout.decode("utf-8").strip().split("\t")
        require(after_identity==fields, "RESTART_IDENTITY_MISMATCH")
        flyway("validate")
        history_check(query,11)
        require(row_snapshot(query,original_columns)==before, "RESTART_ORIGINAL_ROW_VALUES_CHANGED")
        require(query("SHOW GRANTS FOR CURRENT_USER();")==grants and migrator_grants()==migration_grants,
                "RESTART_GRANTS_CHANGED")
        print("V11_RESTART_AND_FLYWAY_VALIDATE=PASS", flush=True)
        require(backup.stat().st_size==a.bytes and hashlib.sha256(backup.read_bytes()).hexdigest().lower()==a.sha256.lower(), "ORIGINAL_BACKUP_CHANGED")
        print("ORIGINAL_BACKUP_UNCHANGED=PASS")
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
    print("PRIVATE_UPGRADE_RESULT=" + ("PASS_BOUNDED" if passed else "NOT_ACCEPTED"))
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
