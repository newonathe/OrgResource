"""Build and smoke one edition from a freshly verified ephemeral source archive."""
import base64
import hashlib
import http.cookiejar
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import secrets
import stat
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

helper_path = Path(__file__).with_name("196_VERIFY_PROFESSOR_PROJECTION.py")
spec = importlib.util.spec_from_file_location("projection", helper_path)
projection = importlib.util.module_from_spec(spec)
spec.loader.exec_module(projection)
require = projection.require
require(projection.blob_hash(helper_path.read_bytes()) ==
        "ffa974584f087c6314b94fb82511f38b582a9d29", "projection helper drift")
EDITION = os.environ["PROJECTION_EDITION"]
require(EDITION in ("A", "C"), "unknown edition")
SCHEMA = "orgresource_test" if EDITION == "A" else "orgresource_c1_ci"
PORT = 8080 if EDITION == "A" else 8085
BASE = f"http://127.0.0.1:{PORT}"
SERVICE = os.environ["PROJECTION_MYSQL_CONTAINER"]
NAME = "Projection smoke department"

def run(args, cwd=None, env=None, timeout=300):
    subprocess.run(args, cwd=cwd, env=env, check=True, timeout=timeout)

def output(args, env=None):
    return subprocess.check_output(args, env=env, stderr=subprocess.PIPE, timeout=30).decode().strip()

def db(sql):
    env = dict(os.environ, MYSQL_PWD="root_projection_ci_only")
    return output(["docker","exec","-i","-e","MYSQL_PWD",SERVICE,"mysql","-uroot",
                   "--batch","--skip-column-names",SCHEMA,"-e",sql],env)

def guard_db():
    require(os.environ.get("GITHUB_ACTIONS") == "true", "hosted CI only")
    require(os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted", "GitHub-hosted runner only")
    require(not os.environ.get("DOCKER_HOST") and output(["docker","context","show"]) == "default", "remote Docker refused")
    require(re.fullmatch("[0-9a-f]{64}",SERVICE) is not None,"invalid service identity")
    d = json.loads(output(["docker","inspect",SERVICE]))[0]
    require(d["Id"] == SERVICE and d["Config"]["Image"] == "mysql:8.0.46" and d["State"]["Running"],"wrong service")
    require(d["NetworkSettings"]["Ports"]["3306/tcp"] == [{"HostIp":"127.0.0.1","HostPort":"3306"}],"unexpected DB binding")
    require("MYSQL_DATABASE="+SCHEMA in d["Config"]["Env"],"wrong service schema")
    require(db("SELECT DATABASE(), VERSION()") == SCHEMA + "\t8.0.46", "database identity mismatch")
    require(db("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE()") == "0","not a fresh schema")
    print("PROJECTION_SMOKE_OWNED_EMPTY_MYSQL_OK:"+EDITION,flush=True)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def http_client():
    return urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect(),
                                      urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

def request(client,path,status=200,body=None,csrf=None,method=None,accept="application/json"):
    require(path.startswith("/") and not path.startswith("//"),"invalid local HTTP path")
    headers={"Accept":accept}
    data=None
    if body is not None:
        data=json.dumps(body).encode()
        headers["Content-Type"]="application/json"
    if method=="POST" or data is not None:
        headers["Origin"]=BASE
        if csrf is not None:
            headers["X-CSRF-TOKEN"]=csrf
    req=urllib.request.Request(BASE+path,data=data,headers=headers,method=method)
    try:
        with client.open(req,timeout=5) as response:
            require(response.status==status,"unexpected success HTTP status")
            data=response.read(8*1024*1024+1)
            require(len(data)<=8*1024*1024,"HTTP response too large")
            return data,response.headers
    except urllib.error.HTTPError as e:
        require(e.code==status and status>=400,"unexpected error HTTP status "+str(e.code))
        e.close()
        return b"",{}

def json_req(client,path,status=200,body=None,csrf=None,method=None):
    raw,headers=request(client,path,status,body,csrf,method)
    require("json" in headers.get("Content-Type","").lower(),"expected JSON")
    return json.loads(raw)

def make_archive(work):
    require(projection.blob_hash(projection.MANIFEST.read_bytes())==projection.MANIFEST_BLOB,"manifest drift")
    doc=json.loads(projection.MANIFEST.read_bytes())
    expected=projection.inventory(doc["rows"])
    for ed,(ref,_,count,_) in projection.PINS.items():
        actual=projection.tree_entries(ref)
        listed={r["path"]:(r["sha"],r["mode"],r["size"]) for r in doc["rows"] if r["edition"]==ed}
        require(len(actual)==count and actual==listed,"source tree drift")
    archive=work/"ephemeral.zip"
    with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for dest,row in sorted(expected.items()):
            data=projection.git("cat-file","blob",row["sha"])
            require(len(data)==row["size"] and projection.blob_hash(data)==row["sha"],"source bytes drift")
            info=zipfile.ZipInfo(dest)
            info.create_system=3
            info.external_attr=(stat.S_IFREG|int(row["mode"],8)&0o777)<<16
            info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,data)
    projection.check_archive(archive,expected)
    root=work/"01 - OrgResource Software"
    root.mkdir()
    chosen={dest:row for dest,row in expected.items() if row["edition"]==EDITION}
    with zipfile.ZipFile(archive) as z:
        for dest,row in sorted(chosen.items()):
            target=root.joinpath(*PurePosixPath(dest).parts)
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open("xb") as f:
                f.write(z.read(dest))
            os.chmod(target,int(row["mode"],8)&0o777)
            require(projection.blob_hash(target.read_bytes())==row["sha"],"extracted bytes drift")
    require({x.relative_to(root).as_posix() for x in root.rglob("*") if x.is_file()}==set(chosen),"extracted tree mismatch")
    print(f"PROJECTION_SMOKE_EXTRACTED_OK:{EDITION}:{len(chosen)}",flush=True)
    return root/projection.PINS[EDITION][1],chosen

def build(root):
    version=subprocess.check_output(["javac","-version"],stderr=subprocess.STDOUT,timeout=30).decode().strip()
    require(version.startswith("javac 1.8.") if EDITION=="A" else re.match(r"^javac 21(?:\.|$)",version) is not None,"wrong compiler")
    require(re.match(r"^v24\.",output(["node","--version"])) is not None,"wrong Node")
    print("PROJECTION_SMOKE_TOOLCHAIN:"+EDITION+":"+version+":"+output(["node","--version"]),flush=True)
    front=root/("frontend" if EDITION=="A" else "extended/frontend")
    run(["npm","ci"],front)
    run(["npm","run","build"],front)
    if EDITION=="A":
        run(["bash","mvnw","-B","-Pbundle-react-ui","-DskipTests","clean","package"],root/"backend",timeout=600)
        jar=root/"backend/target/orgresource-0.1.0-SNAPSHOT.jar"
    else:
        run(["bash","./backend/mvnw","-B","-f","extended/backend/pom.xml","-DskipTests","clean","package"],root,timeout=600)
        jar=root/"extended/backend/target/extended-backend-0.1.0-SNAPSHOT.jar"
    require(jar.is_file() and not jar.is_symlink(),"missing built executable")
    print("PROJECTION_SMOKE_BUILD_OK:"+EDITION+":"+hashlib.sha256(jar.read_bytes()).hexdigest(),flush=True)
    return jar

def verify_jar(jar,chosen):
    with zipfile.ZipFile(jar) as z:
        names=z.namelist()
        prefix="BOOT-INF/classes/static/"
        require(names.count(prefix+"index.html")==1,"missing packaged UI")
        html=z.read(prefix+"index.html")
        match=re.search(rb'assets/index-[A-Za-z0-9_-]+\.js',html)
        require(match is not None,"missing packaged JS reference")
        asset=match.group().decode()
        require(names.count(prefix+asset)==1,"missing packaged JS asset")
        js=z.read(prefix+asset)
        if EDITION=="C":
            migrations={r["path"].split("/src/main/resources/",1)[1]:r for r in chosen.values()
                        if "/src/main/resources/db/migration/" in r["path"]}
            require(len(migrations)==7,"migration source count")
            actual={n.removeprefix("BOOT-INF/classes/") for n in names if n.startswith("BOOT-INF/classes/db/migration/") and n.endswith(".sql")}
            require(actual==set(migrations),"migration JAR membership")
            for path,row in migrations.items():
                require(names.count("BOOT-INF/classes/"+path)==1 and projection.blob_hash(z.read("BOOT-INF/classes/"+path))==row["sha"],"migration JAR byte drift")
            print("PROJECTION_SMOKE_C_MIGRATIONS_PACKAGED_OK:7",flush=True)
        return html,asset,js

def smoke(jar,work,html,asset,js):
    guard_db()
    url=f"jdbc:mysql://127.0.0.1:3306/{SCHEMA}?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=UTC"
    env=dict(os.environ)
    for key in list(env):
        if key.startswith(("ORG_","ORGRESOURCE_","EXT_","SPRING_","JAVA_TOOL_OPTIONS","JDK_JAVA_OPTIONS","_JAVA_OPTIONS")):
            env.pop(key)
    args=["java","-Duser.timezone=Asia/Manila","-jar",str(jar)]
    if EDITION=="A":
        env.update(ORG_TEST_DB_URL=url,ORG_TEST_DB_USER=SCHEMA,ORG_TEST_DB_PASSWORD="projection_ci_only",
                   ORGRESOURCE_REMINDERS_MODE="DISABLED")
        args.append("--spring.profiles.active=test")
    else:
        pw=secrets.token_hex(24)
        env.update(EXT_DB_URL=url,EXT_DB_USER=SCHEMA,EXT_DB_PASSWORD="projection_ci_only",
                   EXT_DB_MIGRATION_URL=url,EXT_DB_MIGRATION_USER="root",EXT_DB_MIGRATION_PASSWORD="root_projection_ci_only",
                   EXT_BOOTSTRAP_SLUG="projection-fixture",EXT_BOOTSTRAP_ORG_NAME="Fictional Projection Workspace",
                   EXT_BOOTSTRAP_USERNAME="projection-owner",EXT_BOOTSTRAP_DISPLAY_NAME="Projection Owner",
                   EXT_BOOTSTRAP_PASSWORD=pw,EXT_SMS_ENABLED="false",EXT_REMINDER_MODE="DISABLED",
                   EXT_SERVER_PORT=str(PORT),EXT_CONTACT_ENCRYPTION_KEY=base64.b64encode(secrets.token_bytes(32)).decode(),
                   SPRING_PROFILES_ACTIVE="c1-test")
        # C1Application only provisions the first account with the explicit
        # offline --bootstrap argument. A normal fresh-server launch does not.
        with (work/"private-fictional-bootstrap.log").open("xb") as sink:
            subprocess.run(args+["--bootstrap"],cwd=work,env=env,stdout=sink,
                           stderr=subprocess.STDOUT,check=True,timeout=120)
        require(db("SELECT (SELECT COUNT(*) FROM organization),(SELECT COUNT(*) FROM user_account),(SELECT COUNT(*) FROM local_credential),(SELECT COUNT(*) FROM membership)")=="1\t1\t1\t1","bootstrap fixture row mismatch")
        for key in list(env):
            if key.startswith("EXT_BOOTSTRAP_"):
                env.pop(key)
        print("PROJECTION_SMOKE_C_EXPLICIT_BOOTSTRAP_OK",flush=True)
    log=work/"private-fictional-runtime.log"
    with log.open("xb") as sink:
        app=subprocess.Popen(args,cwd=work,env=env,stdout=sink,stderr=subprocess.STDOUT,start_new_session=True)
        try:
            client=http_client()
            for attempt in range(75):
                require(app.poll() is None,"application exited before ready")
                try:
                    served,_=request(client,"/",accept="text/html")
                    if served==html:
                        break
                except (urllib.error.URLError,TimeoutError):
                    pass
                time.sleep(2)
            else:
                raise ValueError("application readiness timed out")
            served_js,_=request(client,"/"+asset,accept="application/javascript, text/javascript, */*;q=0.1")
            require(served_js==js,"served JS differs from built JAR")
            print("PROJECTION_SMOKE_BUNDLED_UI_OK:"+EDITION,flush=True)
            csrf=None
            if EDITION=="C":
                request(client,"/api/departments",401)
                csrf=json_req(client,"/api/v2/auth/csrf")["data"]["csrfToken"]
                login=json_req(client,"/api/v2/auth/login",body={"username":"projection-owner","password":pw},csrf=csrf)
                csrf=login["data"]["csrfToken"]
                orgs=json_req(client,"/api/v2/orgs")["data"]
                require(isinstance(orgs,list) and len(orgs)==1,"expected one fictional workspace")
                json_req(client,"/api/v2/session/active-org",body={"organizationId":orgs[0]["id"]},csrf=csrf)
                csrf=json_req(client,"/api/v2/auth/csrf")["data"]["csrfToken"]
                print("PROJECTION_SMOKE_C_AUTH_AND_SELECTION_OK",flush=True)
            before=json_req(client,"/api/departments")
            require(before==[],"expected empty department list")
            made=json_req(client,"/api/departments",201,body={"name":NAME},csrf=csrf)
            require(type(made["id"]) is int and made["id"]>0 and made["name"]==NAME,"create response mismatch")
            after=json_req(client,"/api/departments")
            require(len(after)==1 and after[0]["id"]==made["id"] and after[0]["name"]==NAME,"persisted read mismatch")
            require(db("SELECT COUNT(*) FROM department WHERE name='Projection smoke department'")=="1","MySQL persisted row mismatch")
            if EDITION=="C":
                require(db("SELECT COUNT(*) FROM flyway_schema_history WHERE success=1 AND version IN ('1','2','3','4','5','6','7')")=="7","missing applied migrations")
                require(db("SELECT COUNT(*) FROM flyway_schema_history WHERE success=1 AND version IS NOT NULL")=="7","unexpected applied migrations")
                print("PROJECTION_SMOKE_C_FLYWAY_APPLIED_OK:7",flush=True)
            print("PROJECTION_SMOKE_HTTP_MYSQL_OK:"+EDITION,flush=True)
        finally:
            if app.poll() is None:
                app.terminate()
                try:
                    app.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    app.kill()
                    app.wait(timeout=10)
                    raise ValueError("owned application required force cleanup")
            require(app.poll() is not None,"application remains alive")
            print("PROJECTION_SMOKE_APP_STOPPED:"+EDITION,flush=True)

def main():
    guard_db()
    with tempfile.TemporaryDirectory(prefix="orgresource-build-smoke-") as path:
        work=Path(path)
        root,chosen=make_archive(work)
        jar=build(root)
        html,asset,js=verify_jar(jar,chosen)
        smoke(jar,work,html,asset,js)
    require(not Path(path).exists(),"temporary directory survives")
    print("PROJECTION_SMOKE_CLEANUP_OK:"+EDITION,flush=True)
    print("PROJECTION_SMOKE_NO_ARTIFACT_UPLOAD_NO_DISTRIBUTION",flush=True)

if __name__=="__main__":
    main()
