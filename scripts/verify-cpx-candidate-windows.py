"""Exercise the packaged CPX catalog on a fresh, owned Windows MySQL instance."""
from argparse import ArgumentParser
from contextlib import contextmanager
from datetime import datetime, timedelta
from http.cookiejar import CookieJar
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import tempfile
import time
from urllib.error import HTTPError
from urllib.request import HTTPCookieProcessor, ProxyHandler, Request, build_opener
from uuid import uuid4
import zipfile


def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("--mysql-home", required=True, type=Path)
    parser.add_argument("--confirm-fictional", required=True, action="store_true")
    parser.add_argument("--browser", action="store_true")
    parser.add_argument("--directed-residuals", action="store_true")
    options = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    target = repo / "extended/backend/target"
    jar = target / "extended-backend-0.1.0-SNAPSHOT.jar"
    mysql_home = options.mysql_home.resolve(strict=True)
    mysql = mysql_home / "bin/mysql.exe"
    mysqld = mysql_home / "bin/mysqld.exe"
    assert mysql.is_file() and mysqld.is_file() and jar.is_file()
    version = subprocess.check_output([str(mysqld), "--no-defaults", "--version"], text=True)
    assert "Ver 8.0." in version, "MySQL 8.0 is required"
    assert 'version "21.' in subprocess.run(["java", "-version"], text=True,
                                               capture_output=True, check=True).stderr
    work = Path(tempfile.mkdtemp(prefix="cpx-catalog-", dir=target))
    data = work / "data"
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith((
        "EXT_", "CPX_", "SPRING_", "MYSQL", "C1_", "JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS",
    ))}
    env["MYSQL_TEST_LOGIN_FILE"] = str(work / "absent-login.cnf")
    schema = "orgresource_cpx_" + secrets.token_hex(6)
    owner, member = "catalog-owner", "catalog-member"
    command = ["java", "-jar", str(jar)]
    owner_password, member_password, app_password, ddl_password = (secrets.token_hex(20) for _ in range(4))

    def free_port():
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            return listener.getsockname()[1]

    db_port, app_port = free_port(), free_port()
    while app_port == db_port:
        app_port = free_port()
    origin = f"http://127.0.0.1:{app_port}"
    mysql_args = [str(mysqld), "--no-defaults", f"--basedir={mysql_home}", f"--datadir={data}", "--console"]

    def listeners(port):
        output = subprocess.check_output([str(Path(os.environ["SystemRoot"]) / "System32/netstat.exe"),
                                          "-ano", "-p", "tcp"], text=True, timeout=10)
        return [(fields[1], int(fields[4])) for line in output.splitlines()
                if len(fields := line.split()) == 5 and fields[0] == "TCP"
                and fields[1].rsplit(":", 1)[-1] == str(port) and fields[2] in {"0.0.0.0:0", "[::]:0"}]

    def owned(process, port):
        assert process.poll() is None, "Owned service exited. Inspect private fixture logs."
        assert listeners(port) == [(f"127.0.0.1:{port}", process.pid)], "Unexpected listener identity"

    @contextmanager
    def service(args, settings, stem, port):
        assert not listeners(port), "Reserved port is occupied"
        with (work / (stem + ".log")).open("xb") as log:
            proc = subprocess.Popen(args, cwd=repo, env=settings, stdout=log, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                end = time.monotonic() + 180
                while not listeners(port):
                    assert proc.poll() is None and time.monotonic() < end, f"{stem} failed to start; inspect fixture log"
                    time.sleep(.4)
                owned(proc, port)
                yield proc
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    proc.wait(timeout=20)

    def run(args, settings, stem, expected=True):
        with (work / (stem + ".log")).open("xb") as log:
            result = subprocess.run(args, cwd=repo, env=settings, stdout=log, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, timeout=300, creationflags=subprocess.CREATE_NO_WINDOW)
        assert (result.returncode == 0) == expected, f"{stem} unexpected exit; inspect fixture log"

    def sql(db, statement):
        owned(db, db_port)
        args = [str(mysql), "--no-defaults", "--protocol=TCP", "--host=127.0.0.1", f"--port={db_port}",
                "--user=root", "--skip-password", "--connect-timeout=2", "--batch", "--raw", "--skip-column-names"]
        result = subprocess.run(args, input=statement, text=True, capture_output=True, env=env, timeout=30)
        return result

    def verified_sql(db, statement):
        result = sql(db, statement)
        assert result.returncode == 0, "Fixture SQL failed"
        return result.stdout.strip()

    class Session:
        def __init__(self, process):
            self.process = process
            self.http = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))
            self.csrf = None

        def send(self, path, body=None, status=200, headers=None, raw=False):
            owned(self.process, app_port)
            used = dict(headers or {})
            data = None
            if body is not None:
                data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
                used["Origin"] = origin
                used.setdefault("Content-Type", "application/json")
                if self.csrf:
                    used["X-CSRF-TOKEN"] = self.csrf
            try:
                response = self.http.open(Request(origin + path, data, used), timeout=35)
            except HTTPError as error:
                response = error
            with response:
                payload = response.read()
                if status is None:
                    decoded = json.loads(payload)
                    assert isinstance(decoded, dict), "Expected JSON response envelope"
                    return response.status, decoded.get("data", decoded), response.headers.get("ETag")
                assert response.status == status, f"{path}: expected {status}, observed {response.status}"
                if raw:
                    return payload
                decoded = json.loads(payload)
                return decoded.get("data", decoded) if isinstance(decoded, dict) else decoded

        def login(self, username, password, org=None):
            self.csrf = self.send("/api/v2/auth/csrf")["csrfToken"]
            note = self.send("/api/v2/auth/login", {"username": username, "password": password})
            self.csrf = note["csrfToken"]
            org = org or self.send("/api/v2/orgs")[0]["id"]
            self.send("/api/v2/session/active-org", {"organizationId": org})
            self.csrf = self.send("/api/v2/auth/csrf")["csrfToken"]
            return "/api/v2/orgs/" + org

        def mutation(self, path, changes, version, status=200, token=None):
            operation, key = token or (str(uuid4()), secrets.token_hex(16))
            return self.send(path, dict(changes, operationId=operation), status,
                             {"If-Match": f'"v{version}"', "Idempotency-Key": key})

        def csv(self, path, content, status=200, fields=None, key=None):
            return self.multipart(path, content, "text/csv", "fictional.csv", status, fields,
                                  {"Idempotency-Key": key} if key else None)

        def multipart(self, path, content, content_type, filename, status=200, fields=None, extra=None):
            boundary = "fixture-" + secrets.token_hex(16)
            marker = ("--" + boundary + "\r\n").encode("ascii")
            data = marker + f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'.encode("ascii")
            data += f"Content-Type: {content_type}\r\n\r\n".encode("ascii") + content + b"\r\n"
            for name, value in (fields or {}).items():
                data += marker + f'Content-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode("ascii")
            closing = ("--" + boundary + "--\r\n").encode("ascii")
            headers = {"Content-Type": "multipart/form-data; boundary=" + boundary}
            headers.update(extra or {})
            return self.send(path, data + closing, status, headers)

    with zipfile.ZipFile(jar) as archive:
        names = zipfile.Path(archive, "BOOT-INF/classes/db/migration/").iterdir()
        assert sorted(x.name.split("__")[0] for x in names if x.name.endswith(".sql")) == [f"V{n}" for n in range(1, 8)]
        packaged = archive.read("BOOT-INF/classes/static/index.html")
        assert b"assets/index-" in packaged
    run(mysql_args + ["--initialize-insecure"], env, "mysql-init")
    flags = [f"--port={db_port}", "--bind-address=127.0.0.1", "--mysqlx=0", "--no-monitor", "--skip-log-bin"]
    with service(mysql_args + flags, env, "mysql", db_port) as db:
        uuid, datadir = verified_sql(db, "SELECT @@server_uuid,@@datadir").split("\t")
        assert Path(datadir).resolve() == data.resolve()
        verified_sql(db, f"CREATE DATABASE {schema} CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;"
                     f"CREATE USER 'fixture_app'@'127.0.0.1' IDENTIFIED BY '{app_password}';"
                     f"CREATE USER 'fixture_ddl'@'127.0.0.1' IDENTIFIED BY '{ddl_password}';"
                     f"GRANT ALL PRIVILEGES ON {schema}.* TO 'fixture_ddl'@'127.0.0.1';")
        url = f"jdbc:mysql://127.0.0.1:{db_port}/{schema}"
        settings = dict(env, EXT_DB_URL=url, EXT_DB_USER="fixture_app", EXT_DB_PASSWORD=app_password,
                        EXT_DB_MIGRATION_USER="fixture_ddl", EXT_DB_MIGRATION_PASSWORD=ddl_password,
                        EXT_SERVER_PORT=str(app_port), EXT_SMS_ENABLED="false",
                        EXT_REMINDER_MODE="DISABLED", SPRING_PROFILES_ACTIVE="c1-test")
        bootstrap = dict(settings, EXT_BOOTSTRAP_SLUG="fixture-catalog",
                         EXT_BOOTSTRAP_ORG_NAME="Fictional Catalog Workshop",
                         EXT_BOOTSTRAP_USERNAME=owner, EXT_BOOTSTRAP_DISPLAY_NAME="Catalog Owner",
                         EXT_DB_USER="fixture_ddl", EXT_DB_PASSWORD=ddl_password,
                         EXT_BOOTSTRAP_PASSWORD=owner_password)
        run(command + ["--bootstrap"], bootstrap, "bootstrap-v7")
        for table in verified_sql(db, f"USE {schema}; SHOW TABLES").splitlines():
            assert table.replace("_", "").isalnum()
            rights = {"flyway_schema_history": "SELECT", "stock_movement": "SELECT,INSERT",
                      "audit_event": "SELECT,INSERT"}.get(table, "SELECT,INSERT,UPDATE,DELETE")
            verified_sql(db, f"GRANT {rights} ON {schema}.{table} TO 'fixture_app'@'127.0.0.1'")
        with service(command, settings, "baseline-v7", app_port) as server:
            client = Session(server)
            path = client.login(owner, owner_password)
            client.send(path + "/my-department", status=404)
            home = client.send("/api/departments", {"name": "Fixture Equipment"}, 201)["id"]
            other = client.send("/api/departments", {"name": "Fixture Events"}, 201)["id"]
            resource = client.send("/api/resources", {"name": "Fixture tripods", "type": "REUSABLE", "totalQuantity": 5}, 201)
            shared = client.send("/api/resources", {"name": "Fixture labels", "type": "CONSUMABLE", "totalQuantity": 20}, 201)
            grant = client.send(path + "/invitations", {"role": "MEMBER"}, 201)["bearerToken"]
            invite = Session(server)
            invite.csrf = invite.send("/api/v2/auth/csrf")["csrfToken"]
            member_id = invite.send("/api/v2/invitations/redeem", {"bearerToken": grant, "username": member,
                "displayName": "Catalog Member", "password": member_password}, 201)["membershipId"]
        versions = f"SELECT version,checksum FROM {schema}.flyway_schema_history WHERE version IS NOT NULL ORDER BY installed_rank"
        snapshot = f"SELECT id,name,type,total_quantity,version FROM {schema}.resource ORDER BY id"
        before = verified_sql(db, snapshot)
        prior = verified_sql(db, versions)
        candidate = dict(settings, SPRING_PROFILES_ACTIVE="c1-test,cpx-candidate")
        run(command, candidate, "unprepared-refusal", expected=False)
        assert verified_sql(db, versions) == prior, "Startup unexpectedly applied a candidate migration"
        migrate = dict(env, CPX_MIGRATION_URL=url, CPX_MIGRATION_USER="fixture_ddl",
                       CPX_MIGRATION_PASSWORD=ddl_password, CPX_MIGRATION_SERVER_UUID=uuid,
                       CPX_MIGRATION_CONFIRM="MIGRATE FICTIONAL " + schema)
        run(command + ["--migrate-cpx-candidate"], dict(migrate, CPX_MIGRATION_SERVER_UUID=str(uuid4())),
            "migration-wrong-uuid", expected=False)
        assert verified_sql(db, versions) == prior
        run(command + ["--migrate-cpx-candidate"], migrate, "upgrade-v8")
        assert verified_sql(db, versions).startswith(prior + "\n8\t")
        assert verified_sql(db, snapshot) == before
        verified_sql(db, f"GRANT SELECT,INSERT,DELETE ON {schema}.project_request_member TO 'fixture_app'@'127.0.0.1';"
                     f"GRANT SELECT,INSERT ON {schema}.cpx_resource_import TO 'fixture_app'@'127.0.0.1';")
        verified_sql(db, f"USE {schema}; SET @foreign=UUID_TO_BIN(UUID()); "
                     "INSERT INTO organization(public_id,slug,display_name,status,version,created_at,updated_at) "
                     "VALUES(@foreign,'catalog-foreign','Foreign Fiction','ACTIVE',0,NOW(),NOW()); "
                     "INSERT INTO department(organization_id,name,name_key) VALUES(LAST_INSERT_ID(),'Foreign department','foreign department');")
        foreign_dept = int(verified_sql(db, f"SELECT id FROM {schema}.department WHERE name_key='foreign department'"))
        foreign_org = verified_sql(db, f"SELECT BIN_TO_UUID(public_id) FROM {schema}.organization WHERE slug='catalog-foreign'")
        target_id = resource["publicId"]
        metadata = f"{path}/resources/{target_id}/metadata"
        archive_path = f"{path}/resources/{target_id}/archive"
        assignment = f"{path}/members/{member_id}/department"
        with service(command, candidate, "candidate", app_port) as server:
            client = Session(server)
            path = client.login(owner, owner_password)
            assert client.send("/", raw=True) == packaged
            assert client.send("/api/v2/demo/metadata")["catalogEnabled"] is True
            guest = Session(server)
            guest.send(path + "/catalog", status=401)
            outsider = Session(server)
            outsider.login(member, member_password)
            outsider.send("/api/v2/orgs/" + foreign_org + "/catalog", status=404)
            outsider.send("/api/resources", status=403)
            outsider.send("/api/v2/workspace/resources", status=403)
            outsider.send("/api/v2/workspace/overview", status=403)
            outsider.send(metadata, status=403)
            initial = client.send(metadata)
            change = {"departmentId": other, "category": "Camera support", "unit": "piece", "location": "Private cabinet", "description": "Fictional fixture"}
            client.mutation(metadata, dict(change, departmentId=foreign_dept), initial["version"], 404)
            op = (str(uuid4()), secrets.token_hex(16))
            row = client.mutation(metadata, change, initial["version"], token=op)
            assert row["departmentId"] == other and row["version"] == initial["version"] + 1
            assert client.mutation(metadata, change, initial["version"], token=op) == row
            client.mutation(metadata, change, initial["version"], 412)
            assert [item["id"] for item in outsider.send(path + "/catalog")["items"]] == [shared["publicId"]]
            membership = client.send(assignment)
            client.mutation(assignment, {"departmentId": home}, membership["version"])
            assert outsider.send(path + "/my-department")["departmentName"] == "Fixture Equipment"
            member_page = outsider.send(path + "/catalog?limit=1")
            assert "totalQuantity" not in member_page["items"][0] and "location" not in member_page["items"][0]
            assert member_page["nextCursor"]
            client.send(path + "/catalog?limit=1&cursor=" + member_page["nextCursor"], status=404)
            outsider.send(path + "/catalog?departmentId=" + str(foreign_dept), status=404)
            outsider.send(path + "/catalog?includeArchived=true", status=403)
            outsider.mutation(archive_path, {}, row["version"], 403)

            now = datetime.now()
            project = client.send("/api/projects", {"departmentId": home, "name": "Fixture Event",
                "startAt": (now + timedelta(days=1)).isoformat(timespec="seconds"),
                "endAt": (now + timedelta(days=2)).isoformat(timespec="seconds")}, 201)
            requirement = client.send("/api/requirements",
                {"projectId": project["id"], "resourceId": resource["id"], "quantity": 2}, 201)
            client.mutation(archive_path, {}, row["version"], 409)
            client.send(f"/api/requirements/{requirement['id']}/delete", {}, 200)
            archived = client.mutation(archive_path, {}, row["version"])
            assert archived["archived"]
            assert not outsider.send(path + "/catalog?departmentId=" + str(other))["items"]
            assert any(item["id"] == target_id and item["archived"] for item in client.send(path + "/catalog?includeArchived=true")["items"])
            client.send("/api/requirements",
                {"projectId": project["id"], "resourceId": resource["id"], "quantity": 1}, 409)
            restored = client.mutation(f"{path}/resources/{target_id}/unarchive", {}, archived["version"])
            assert not restored["archived"]
            requirement = client.send("/api/requirements",
                {"projectId": project["id"], "resourceId": resource["id"], "quantity": 2}, 201)
            project_id = verified_sql(db, f"SELECT BIN_TO_UUID(public_id) FROM {schema}.project WHERE id={int(project['id'])}")
            requirement_id = verified_sql(db, f"SELECT BIN_TO_UUID(public_id) FROM {schema}.resource_requirement WHERE id={int(requirement['id'])}")
            access = path + f"/projects/{project_id}/request-membership"
            selection = path + "/requestable-requirements?projectId=" + project_id
            receipt_path = path + "/operations/"
            operation = (str(uuid4()), secrets.token_hex(16))
            request_body = {"requirementId": requirement_id, "quantity": 1}
            outsider.send(selection, status=404)
            outsider.mutation(path + "/self-requests", request_body, 0, 404, operation)
            assert outsider.send(path + "/requestable-projects")["items"] == []
            current = client.send(access + "?membershipId=" + member_id)
            assert not current["granted"]
            granted = client.mutation(access, {"membershipId": member_id, "granted": True}, current["version"])
            assert granted["granted"]
            assert outsider.send(selection)["items"][0]["id"] == requirement_id
            request = outsider.mutation(path + "/self-requests", request_body, 0, 201, operation)
            assert request["status"] == "PENDING" and request["quantity"] == 1
            assert outsider.mutation(path + "/self-requests", request_body, 0, 201, operation) == request
            assert outsider.send(receipt_path + operation[0])["id"] == request["id"]
            client.send(receipt_path + operation[0], status=404)
            client.mutation(f"{path}/self-requests/{request['id']}/cancel", {}, request["version"], 404)
            assert outsider.send(path + "/my-requests")["items"][0]["id"] == request["id"]
            revoked = client.mutation(access, {"membershipId": member_id, "granted": False}, granted["version"])
            assert not revoked["granted"]
            outsider.send(selection, status=404)
            cancelled = outsider.mutation(f"{path}/self-requests/{request['id']}/cancel", {}, request["version"])
            assert cancelled["status"] == "CANCELLED"
            assert outsider.send(path + "/my-requests")["items"][0]["status"] == "CANCELLED"
            assert verified_sql(db, f"SELECT total_quantity FROM {schema}.resource WHERE id={int(resource['id'])}") == "5"
            assert verified_sql(db, f"SELECT COUNT(*) FROM {schema}.stock_movement") == "2"
            uploads = path + "/resource-imports"
            header = b"name,type,quantity,department,unit,category,location,description\n"
            content = header + b"Fixture bins,REUSABLE,3,Fixture Equipment,piece,Storage,,\nFixture labels zero,CONSUMABLE,0,,,,,\n"
            outsider.csv(uploads + "/preview", content, 403)
            client.csv(uploads + "/preview", b"\xc3(", 400)
            preview = client.csv(uploads + "/preview", content)
            assert preview["valid"] and preview["rowCount"] == 2
            duplicate = client.csv(uploads + "/preview", content + b"fixture bins,REUSABLE,1,,,,,\n")
            assert not duplicate["valid"] and duplicate["errors"][0]["code"] == "DUPLICATE_IN_FILE"
            operation, key = str(uuid4()), secrets.token_hex(16)
            fields = {"operationId": operation, "previewDigest": preview["normalizedDigest"]}
            client.csv(uploads, content.replace(b"REUSABLE,3", b"REUSABLE,4"), 409, fields, key)
            assert verified_sql(db, f"SELECT COUNT(*) FROM {schema}.resource") == "2"
            imported = client.csv(uploads, content, 201, fields, key)
            assert imported["createdCount"] == 2 and len(set(imported["resourceIds"])) == 2
            assert verified_sql(db, f"SELECT COUNT(*) FROM {schema}.stock_movement") == "3"
            assert verified_sql(db, f"SELECT COUNT(*) FROM {schema}.cpx_resource_import") == "1"
            verified_sql(db, f"DELETE FROM {schema}.idempotency_key WHERE operation_public_id=UUID_TO_BIN('{operation}',0)")
            assert client.csv(uploads, content, 201, fields, key) == imported
            assert client.send(uploads + "/" + operation) == imported
            outsider.send(uploads + "/" + operation, status=403)
            assert verified_sql(db, f"SELECT COUNT(*) FROM {schema}.resource") == "4"
            reports = path + "/reports/export"
            for dataset in ("PROJECT_REQUIREMENTS", "ALLOCATION_CUSTODY", "STOCK_RECONCILIATION"):
                body = {"dataset": dataset, "format": "TENANT_JSON", "schemaVersion": 1, "limit": 1, "projectId": project_id}
                outsider.send(reports, body, 403)
                output = client.send(reports, body)
                assert output["manifest"]["consistency"] == "SINGLE_REQUEST_SNAPSHOT"
                assert output["manifest"]["rowCount"] == 1 and output["rows"]
                assert "borrowerName" not in output["columns"]
                client.send(reports, dict(body, extra="unexpected"), 400)
                client.send(reports, dict(body, format="CSV"), headers={"Accept": "text/csv"}, raw=True)
            settled_resource = client.send("/api/resources", {"name": "Fictional cameras", "type": "REUSABLE", "totalQuantity": 10}, 201)
            settled_requirement = client.send("/api/requirements",
                {"projectId": project["id"], "resourceId": settled_resource["id"], "quantity": 7}, 201)
            verified_sql(db, f"UPDATE {schema}.project SET start_at=DATE_SUB(UTC_TIMESTAMP()+INTERVAL 8 HOUR, INTERVAL 1 HOUR) "
                         f"WHERE id={int(project['id'])}")
            members = []
            for count in (5, 2):
                row = client.send("/api/allocations", {"requirementId": settled_requirement["id"],
                    "quantity": count, "borrowerName": "Fictional borrow " + str(count)}, 201)
                access_path = path + "/allocations/" + row["publicId"]
                base_state = client.send(access_path)
                approved = client.mutation(access_path + "/approve", {}, base_state["version"])
                members.append((access_path, approved))
            active, ready = members[0]
            issued = client.mutation(active + "/issue", {}, ready["version"])
            stock = path + "/resources/" + settled_resource["publicId"]
            assert client.send(stock)["availableQuantity"] == 3
            forecast = stock + "/reservation-forecast?startAt=" + (now + timedelta(hours=2)).isoformat(timespec="seconds") \
                + "&endAt=" + (now + timedelta(hours=4)).isoformat(timespec="seconds")
            assert client.send(forecast)["conservativeAvailableQuantity"] == 3
            outsider.send(forecast, status=403)
            settlement = active + "/settlements"
            assert client.send(settlement)["outstandingQuantity"] == 5
            event = (str(uuid4()), secrets.token_hex(16))
            usable = {"kind": "RETURN_USABLE", "quantity": 2}
            client.mutation(settlement, usable, issued["version"], token=event)
            assert client.send(stock)["availableQuantity"] == 5
            partial = client.send(settlement)
            assert partial["outstandingQuantity"] == 3
            client.mutation(active + "/return", {}, partial["version"], 409)
            client.mutation(settlement, {"kind": "WRITE_OFF_DAMAGED", "quantity": 1}, partial["version"])
            damaged = client.send(settlement)
            assert damaged["outstandingQuantity"] == 2 and damaged["damagedWrittenOffQuantity"] == 1
            current_stock = client.send(stock)
            assert current_stock["totalQuantity"] == 9 and current_stock["availableQuantity"] == 5
            client.mutation(settlement, usable, damaged["version"])
            closed = client.send(settlement)
            assert closed["outstandingQuantity"] == 0 and closed["status"] == "SETTLED_WITH_LOSS"
            assert client.send(stock)["availableQuantity"] == 7
            assert client.send(forecast)["conservativeAvailableQuantity"] == 7
            verified_sql(db, f"DELETE FROM {schema}.idempotency_key WHERE operation_public_id=UUID_TO_BIN('{event[0]}',0)")
            replay = client.mutation(settlement, usable, issued["version"], token=event)
            assert replay["operationId"] == event[0] and client.send(stock)["availableQuantity"] == 7
            details = path + "/catalog/" + target_id
            jpg = (repo / "postman/fixtures/academic-demo-image.png").read_bytes()
            prior_image = client.send(details)
            assert not prior_image["imageAvailable"]
            version = client.send(metadata)["version"]
            image_headers = {"If-Match": f'"v{version}"'}
            picture = path + "/resources/" + target_id + "/image"
            outsider.multipart(picture, jpg, "image/png", "fixture.png", 403, extra=image_headers)
            uploaded = client.multipart(picture, jpg, "image/png", "fixture.png", extra=image_headers)
            assert uploaded["size"] == len(jpg) and uploaded["version"] == version + 1
            client.multipart(picture, jpg, "image/png", "fixture.png", 412, extra=image_headers)
            assert outsider.send(details + "/image", raw=True) == jpg
            assert outsider.send(details)["imageAvailable"]
            assert outsider.send(path + "/inbox")["pendingApprovals"] is None
            assert client.send(path + "/inbox")["pendingApprovals"] >= 0
            if options.browser:
                frontend = repo / "extended/frontend"
                browser = dict(env, EXT_E2E_BASE_URL=origin, CPX_E2E_USERNAME=owner, CPX_E2E_PASSWORD=owner_password,
                               CPX_E2E_ORG=path.rsplit("/", 1)[-1], CPX_E2E_RESOURCE=target_id,
                               CPX_E2E_QR_OUT=str(work / "fictional-qr.png"))
                run(["node", str(frontend / "node_modules/@playwright/test/cli.js"), "test",
                     "--config", str(frontend / "playwright.config.ts"), "e2e/cpx-candidate.spec.ts"], browser, "browser")
                print("CPX_PACKAGED_BROWSER_OK", flush=True)
            if options.directed_residuals:
                # Separate opt-in probes after all original candidate assertions.
                # The owned database is wholly fictional; do not print raw rows.
                tables = ("department", "project", "resource", "resource_requirement",
                          "allocation", "stock_movement", "audit_event",
                          "idempotency_key", "cpx_resource_import")
                columns = {}
                for table in tables:
                    names = verified_sql(db, f"SELECT COLUMN_NAME FROM information_schema.COLUMNS "
                                         f"WHERE TABLE_SCHEMA='{schema}' AND TABLE_NAME='{table}' "
                                         "ORDER BY ORDINAL_POSITION").splitlines()
                    assert names and all(n.isascii() and n.replace("_", "").isalnum() for n in names)
                    columns[table] = names

                def facts():
                    # Every field, including NULL and binary values; sort the
                    # entire row multiset, retaining duplicate rows.
                    out = {}
                    for table, names in columns.items():
                        encoded = ",".join(f"HEX(CAST(`{name}` AS BINARY))" for name in names)
                        rows = verified_sql(db, f"SELECT JSON_ARRAY({encoded}) FROM {schema}.{table}")
                        out[table] = sorted(rows.splitlines())
                    return out

                def observe(label, call):
                    before = facts()
                    status, data, etag = call()
                    changed = [name for name, rows in facts().items() if rows != before[name]]
                    assert not changed, f"{label}: unexpected writes in {changed}"
                    assert isinstance(data, dict), f"{label}: unexpected response shape"
                    print(json.dumps({"probe": label, "status": status,
                                      "code": data.get("code"), "etag": etag,
                                      "exact_nine_table_equality": True}), flush=True)
                    return status, data, etag

                # Different actor with the same stock role; do not mistake a
                # MEMBER role denial for the original-actor binding check.
                grant = client.send(path + "/invitations", {"role": "CUSTODIAN"}, 201)["bearerToken"]
                custodian_password = secrets.token_hex(20)
                redeem = Session(server)
                redeem.csrf = redeem.send("/api/v2/auth/csrf")["csrfToken"]
                redeem.send("/api/v2/invitations/redeem",
                            {"bearerToken": grant, "username": "residual-custodian",
                             "displayName": "Fictional Residual Custodian",
                             "password": custodian_password}, 201)
                custodian = Session(server)
                assert custodian.login("residual-custodian", custodian_password) == path

                # CPX03: reuse the actual committed import, whose short-term
                # receipt was pruned by the original fixture.
                renamed = client.send(f"/api/departments/{home}/update",
                                      {"name": "Fixture Equipment Renamed"})
                assert renamed["name"] == "Fixture Equipment Renamed"
                status, body, _ = observe("CPX03_RENAMED_DEPARTMENT_POST",
                                          lambda: client.csv(uploads, content, None, fields, key))
                if status == 201:
                    assert body == imported
                else:
                    assert status == 409 and body.get("code") == "CSV_PREVIEW_CHANGED"
                status, body, _ = observe("CPX03_RENAMED_DEPARTMENT_GET",
                                          lambda: client.send(uploads + "/" + fields["operationId"], status=None))
                assert status == 200 and body == imported
                client.send(f"/api/departments/{home}/update", {"name": "Fixture Equipment"})
                status, body, _ = observe("CPX03_CHANGED_CONTENT",
                                          lambda: client.csv(uploads, content.replace(b"REUSABLE,3", b"REUSABLE,4"),
                                                             None, fields, key))
                assert status == 409 and body.get("code") == "CSV_PREVIEW_CHANGED"
                status, body, _ = observe("CPX03_OTHER_STOCK_ACTOR_GET",
                                          lambda: custodian.send(uploads + "/" + fields["operationId"], status=None))
                assert status == 404
                status, body, _ = observe("CPX03_OTHER_STOCK_ACTOR_POST",
                                          lambda: custodian.csv(uploads, content, None, fields, key))
                assert status == 409 and body.get("code") == "OPERATION_ID_REUSED"

                # CPX05: use the second original APPROVED allocation (2 units).
                # Keep both new operation receipts live; never reuse pruned keys.
                second, second_ready = members[1]
                second_issued = client.mutation(second + "/issue", {}, second_ready["version"])
                route = second + "/settlements"
                one = {"kind": "RETURN_USABLE", "quantity": 1}
                op_a = (str(uuid4()), secrets.token_hex(16))
                op_b = (str(uuid4()), secrets.token_hex(16))

                def settlement_request(actor, token, body, version):
                    return actor.send(route, dict(body, operationId=token[0]), None,
                                      {"If-Match": f'"v{version}"', "Idempotency-Key": token[1]})

                status, first_fact, first_etag = settlement_request(client, op_a, one, second_issued["version"])
                assert status == 200 and first_fact["operationId"] == op_a[0] and first_etag
                status, replay_fact, replay_etag = observe("CPX05_IMMEDIATE_REPLAY",
                    lambda: settlement_request(client, op_a, one, second_issued["version"]))
                assert status == 200 and replay_fact["operationId"] == op_a[0]
                assert replay_fact == first_fact and replay_etag == first_etag, "Live settlement replay changed"
                state = client.send(route)
                assert state["outstandingQuantity"] == 1
                status, second_fact, second_etag = settlement_request(client, op_b, one, state["version"])
                assert status == 200 and second_fact["operationId"] == op_b[0] and second_etag
                status, body, _ = observe("CPX05_OTHER_BOUND_KEY",
                    lambda: settlement_request(client, (op_a[0], op_b[1]), one, second_issued["version"]))
                assert status == 409 and body.get("code") == "IDEMPOTENCY_KEY_REUSED"
                status, body, _ = observe("CPX05_CHANGED_BODY",
                    lambda: settlement_request(client, op_a, dict(one, quantity=2), second_issued["version"]))
                assert status == 409 and body.get("code") == "OPERATION_ID_REUSED"
                status, body, _ = observe("CPX05_OTHER_STOCK_ACTOR",
                    lambda: settlement_request(custodian, op_a, one, second_issued["version"]))
                assert status == 409 and body.get("code") == "OPERATION_ID_REUSED"
                assert client.send(route)["outstandingQuantity"] == 0
                # Report229: new isolated fictional resources; do not alter the
                # existing import/settlement observations or use a real clock override.
                clock_base = datetime.fromisoformat(verified_sql(db,
                    "SELECT DATE_FORMAT(UTC_TIMESTAMP()+INTERVAL 8 HOUR,'%Y-%m-%dT%H:%i:%s')"))
                start = clock_base + timedelta(days=2)
                touch = start + timedelta(hours=2)
                end = touch + timedelta(hours=2)

                def local(value):
                    return value.isoformat(timespec="seconds")

                def project_for(label, begin, finish):
                    return client.send("/api/projects", {"departmentId": home, "name": label,
                        "startAt": local(begin), "endAt": local(finish)}, 201)

                def public_project(row):
                    return verified_sql(db, f"SELECT BIN_TO_UUID(public_id) FROM {schema}.project "
                                            f"WHERE id={int(row['id'])}")

                def approved_for(project_row, resource_row, quantity):
                    req = client.send("/api/requirements", {"projectId": project_row["id"],
                        "resourceId": resource_row["id"], "quantity": quantity}, 201)
                    allocation = client.send("/api/allocations", {"requirementId": req["id"],
                        "quantity": quantity, "borrowerName": "Fictional forecast borrower"}, 201)
                    uri = path + "/allocations/" + allocation["publicId"]
                    ready = client.send(uri)
                    return uri, client.mutation(uri + "/approve", {}, ready["version"])

                reusable = client.send("/api/resources", {"name": "Fictional forecast reusable",
                    "type": "REUSABLE", "totalQuantity": 10}, 201)
                first = project_for("Fictional forecast interval A", start, touch)
                second_project = project_for("Fictional forecast interval B", touch, end)
                past = project_for("Fictional forecast overdue", start, end)
                approved_for(first, reusable, 3)
                approved_for(second_project, reusable, 4)
                overdue_uri, overdue_approved = approved_for(past, reusable, 2)
                # Fixture-only clock positioning, within the owned DB; real API issues stock.
                verified_sql(db, f"UPDATE {schema}.project SET "
                    "start_at=UTC_TIMESTAMP()+INTERVAL 8 HOUR-INTERVAL 2 HOUR,"
                    "end_at=UTC_TIMESTAMP()+INTERVAL 8 HOUR+INTERVAL 2 HOUR "
                    f"WHERE id={int(past['id'])}")
                client.mutation(overdue_uri + "/issue", {}, overdue_approved["version"])
                assert client.send(overdue_uri + "/settlements")["status"] == "ISSUED"
                verified_sql(db, f"UPDATE {schema}.project SET "
                    "end_at=UTC_TIMESTAMP()+INTERVAL 8 HOUR-INTERVAL 1 HOUR "
                    f"WHERE id={int(past['id'])}")

                def check_forecast(label, resource_row, begin, finish, expected):
                    uri = path + "/resources/" + resource_row["publicId"] + "/reservation-forecast"
                    query = uri + "?startAt=" + local(begin) + "&endAt=" + local(finish)
                    status, body, _ = observe(label, lambda: client.send(query, status=None))
                    assert status == 200 and body["guaranteed"] is False
                    observed = tuple(body[k] for k in ("totalQuantity", "currentAvailableQuantity",
                        "plannedPeakCommitment", "conservativeAvailableQuantity", "overdueOutstandingQuantity"))
                    assert observed == expected, f"{label}: expected {expected}, observed {observed}"
                    print(json.dumps({"probe": label, "forecast_values": observed}), flush=True)
                    return uri

                forecast_uri = check_forecast("CPX06_TOUCHING_INTERVALS", reusable, start, end,
                                              (10, 1, 4, 1, 2))
                check_forecast("CPX06_EXCLUSIVE_END_A", reusable, start, touch, (10, 1, 3, 1, 2))
                check_forecast("CPX06_EXCLUSIVE_START_B", reusable, touch, end, (10, 1, 4, 1, 2))
                check_forecast("CPX06_NO_OVERLAP_OVERDUE_CUSTODY", reusable, end,
                               end + timedelta(hours=1), (10, 1, 0, 1, 2))
                for label, begin, finish in (
                    ("PAST", clock_base - timedelta(days=1), start),
                    ("ZERO", start, start), ("REVERSED", end, start),
                    ("OVER_90_DAYS", start, start + timedelta(days=91))):
                    query = forecast_uri + "?startAt=" + local(begin) + "&endAt=" + local(finish)
                    status, body, _ = observe("CPX06_RANGE_" + label,
                        lambda: client.send(query, status=None))
                    assert status == 400 and body.get("code") == "INVALID_FORECAST_RANGE"
                status, body, _ = observe("CPX06_MALFORMED_RANGE",
                    lambda: client.send(forecast_uri + "?startAt=invalid&endAt=" + local(end), status=None))
                assert status == 400 and body.get("code") == "INVALID_FORECAST_RANGE"
                status, _, _ = observe("CPX06_MEMBER_DENIED",
                    lambda: outsider.send(forecast_uri + "?startAt=" + local(start) + "&endAt=" + local(end),
                                          status=None))
                assert status == 403

                consumable = client.send("/api/resources", {"name": "Fictional forecast consumable",
                    "type": "CONSUMABLE", "totalQuantity": 6}, 201)
                approved_for(first, consumable, 2)
                check_forecast("CPX06_CONSUMABLE", consumable, start, end, (6, 4, 2, 4, 0))

                # Compare both route families on exactly the same unused
                # project/resource pair. Modern refusal is the positive control.
                modern_path = path + "/requirements"
                ended_numeric = {"projectId": past["id"], "resourceId": consumable["id"], "quantity": 1}
                ended_uuid = {"projectId": public_project(past), "resourceId": consumable["publicId"],
                              "quantity": 1}
                status, body, _ = observe("REQ_ENDED_UUID",
                    lambda: client.send(modern_path, ended_uuid, status=None))
                assert status == 409 and body.get("code") == "PROJECT_ENDED"
                status, body, _ = observe("REQ_ENDED_NUMERIC",
                    lambda: client.send("/api/requirements", ended_numeric, status=None))
                assert status == 409 and body.get("code") == "PROJECT_ENDED"

                # Modern success and both duplicate paths on a new future pair.
                future_uuid = {"projectId": public_project(second_project),
                               "resourceId": consumable["publicId"], "quantity": 1}
                future_numeric = {"projectId": second_project["id"], "resourceId": consumable["id"], "quantity": 1}
                created = client.send(modern_path, future_uuid, 201)
                assert created["quantity"] == 1
                for label, uri, payload, code in (
                    ("REQ_DUPLICATE_UUID", modern_path, future_uuid, "DATA_CONFLICT"),
                    ("REQ_DUPLICATE_NUMERIC", "/api/requirements", future_numeric, "DEPENDENCY_OR_DUPLICATE")):
                    status, body, _ = observe(label, lambda: client.send(uri, payload, status=None))
                    assert status == 409 and body.get("code") == code
                print("CPX06_REQUIREMENT_OBSERVATIONS_COMPLETE", flush=True)
                print("CPX_DIRECTED_OBSERVATIONS_COMPLETE",
                      flush=True)
        with service(command, candidate, "restart", app_port) as server:
            client = Session(server)
            client.login(owner, owner_password)
            assert client.send(metadata)["version"] == uploaded["version"]
    assert not listeners(db_port) and not listeners(app_port)
    print("CPX_CATALOG_WINDOWS_OK populated_upgrade=true v7_preserved=true roles=true replay=true archive=true self_requests=true csv_import=true reports=true settlement=true forecast=true restart=true")


if __name__ == "__main__":
    main()
