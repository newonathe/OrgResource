# 243 — FreshStock-style review guide and Northflank setup intake

2026-11-30 PHT. Owner directs simple readable evaluator guide like FreshStock and requests help setting up existing deployment in ChatGPT. This supersedes Report242's professor-facing presentation approach, not its safe setup contract. Keep original long guide in authorized private reference custody; do not distribute a second competing professor guide. Product exact 2ea228ab2218d13c58db87e403297fc739f96437; main 96741bbd295a2d1e7b4bbf6a75cb558a793b09bd and deployment branch deploy/northflank-c8-staging 32a4687bd745bfd37b547867e5a72ae1ea623794 re-read. No product/host changes.

## Reference actually inspected

Private FreshStock submission branch exact 744222fcb8aec4afacbb4a95b27f495ad3e4447d, Submission/Guide.docx blob ab7eb3a9c8c14490846ea88b5e2427f3ce871985. Fetched base64 ZIP and decoded DEFLATE word/document.xml in memory; 187 nonempty paragraphs extracted, first 115 and last 45 examined. Read full .github/verification/guide-readability.md and README.md. No private bytes or student details copied into public repo. Style: eight-page guide, direct clicks, expected outputs, practical review path first, source and evidence locators near end, optional command appendix, 11.5pt body, navigable headings. No visual inspection of FreshStock page rasters in this chat. Native Windows authoring receipt records visual QA. This is an actual style-reference inspection, not extrapolation from prior summary. Container ClientError persists; native OrgResource PDF/DOCX cannot be edited/rendered here.

## Professor-facing replacement manuscript (draft, not a rendered artifact)

Target 8–10 A4 pages, 11–12 pt body, simple black headings, white space, normal tables, page numbers, linked contents, one short action block per step. Use real screen captures only if they directly help navigation. No lengthy route/catalogue appendix or internal gate jargon. Full 121 route definitions remain in four submitted Postman collections; retain old 72-page technical reference privately, including per-route fields/error/component steps, repository dictionary, schema and past evidence. The assignment requires Postman definitions for all calls and actual working project/video; the proposal detail was a Part I requirement. The short guide points to the actual source/collections rather than reproducing every contract. Do not remove any software file or collection.

### 1 — Open OrgResource

OrgResource helps student organizations organize projects, equipment and supplies. Departments manage projects. Projects have resource requirements, and allocations track requests, approval, issue, return and consumption.

Open the submitted Eclipse export and extract all files into one folder. Keep backend, frontend and postman together. The online demonstration link may be added only after its exact running revision is verified; until then use the local setup in Appendix A. The project uses Java 21, MySQL 8.0 and a React interface. Sign in with a fictional evaluation account created during setup and select the evaluation workspace. Do not publish passwords; provide any approved evaluator access separately through an authorized channel.

Find a section: Open the app; Create a project and list its needs; Allocate and return resources; Check consumables and invalid actions; Explore additional features; Inspect source, database and Postman; Appendix A: run locally; Appendix B: verification and credits.

### 2 — Create a project and list its needs

1. In Departments, create a fictional Logistics department. Expect it in the department list.
2. In Projects, create Workshop under Logistics. Choose a start time shortly in the future and an end time after it, leaving enough time for the later issue and consume steps.
3. In Resources, create Extension cords (REUSABLE), total 10; and Paper (CONSUMABLE), total 20.
4. In Requirements, add six cords and ten paper units to Workshop. At this point neither requirement is covered; shortages are six and ten. Use returned actual IDs, current dates and authorized role.

### 3 — Allocate and return equipment

Create an allocation request for four cords, using a fictional borrower and SMS consent off. Check Pending; available remains ten. Approve it; available becomes six and covered quantity four, shortage two. When the project begins, issue the four cords; available remains six and status is Issued. Return all four usable cords; available returns to ten, status Returned, and requirement coverage remains four. This example assumes no other holds or issues. Show the allocations and resource balances after each step.

### 4 — Use supplies and check the rules

Create a pending request for six paper units, approve it, then consume during the active project. Initial stock 20, after approval available 14; after consumption total and available both 14. Requirement remains covered by six, shortage four. Create a separate pending allocation, cancel it, and check that it does not hold stock. Try an invalid quantity or approval exceeding available stock; expect refusal and unchanged relevant rows. For deletion, use a separate unused chain including a zero-stock resource with no image or history; delete unused allocation, requirement, resource, project and department in reverse dependency order. Historical stock activity stays recorded. Use actual returned responses.

### 5 — Explore the additional features

Open catalog to inspect resource details and authorized image/link; use My Requests as an eligible member. An approved manager can review requests. The resource QR opens its authenticated detail page. Forecast estimates future availability; it is advisory. Partial returns record usable units, damage and losses separately. Reports export scoped data. Show only controls available to the signed-in role, with fictional data. These are optional after the main walkthrough. SMS is disabled for ordinary operation; controlled loopback Retrofit/Gson verification does not send real SMS.

### 6 — Inspect the implementation

In Eclipse, open backend/src/main/java/edu/orgresource/extended. Follow rest/ResourceRequirementResource.java → service/C1Component.java → service/C1Service.java → repository and domain classes. Jersey maps HTTP and JSON, @Autowired connects the component, Javax Validation checks DTOs, and Spring Data JPA stores rows in MySQL. Use this same actual POST /api/requirements example to debug the executed controller/component/service and saveAndFlush flow.

Five core entities: Department (team), Project (activity under a department), Resource (stock), ResourceRequirement (resource needed by a project), Allocation (request and fulfillment). Project belongs to Department; Requirement belongs to Project and Resource; Allocation belongs to Requirement. Supporting identity/stock/session tables protect access and maintain history. Inspect AllocationRepository for JPQL and inventory queries; C1ReminderScheduler and integration classes for scheduling and Retrofit/Gson; resource image route for PNG/JPEG handling.

Open Postman, import the four collections and local environment from postman/. Use the same local origin; GET auth CSRF, POST login, GET organizations, POST active-org, refresh CSRF. Use actual IDs and private credentials; selected sample requests can be run individually. POST /api/departments creates a row; GET /api/departments lists it; POST /api/requirements creates a requirement. All 121 route definitions are supplied among 331 saved requests across the four collections. Run full collections only on separate disposable fictional fixtures, since the scripts change state and roles. Show MySQL table/row changes via read-only scoped SQL and a restart preserving data. Do not expose credentials/session/contact tables.

### Appendix A — Run locally

Required Java 21, Maven, Node >=20.19 (prefer same tested compatible version), MySQL 8.0, Eclipse and Postman. From extracted root in PowerShell:
```powershell
cd frontend
npm ci
npm run build
cd ../backend
mvn -DskipTests clean package
cd ..
```
The JAR is backend/target/extended-backend-0.1.0-SNAPSHOT.jar. The build command does not run tests.

Retain Report242's exact self-contained isolated MySQL setup (including private input instructions, 18→20 table grants, separate scoped DDL/runtime credentials, bootstrap, candidate offline migration, and restart). Put it in a compact command-oriented appendix of the same guide, rather than requiring the absent verification harness or dumping it in the first walkthrough. Use clear ordered boxes, actual path and variables, no live credential values. Do not suggest a direct remote use of the loopback migration command. After preparation launch java -jar backend/target/extended-backend-0.1.0-SNAPSHOT.jar and open http://127.0.0.1:8085/ (actual configured port). If startup fails, check correct Java, build frontend first, exact database/schema/credentials, and migration status. Do not run Flyway repair or reset an existing schema. This abbreviated manuscript requires insertion of the complete tested appendix before final release. A clean-export evaluator run remains NOT_RUN.

### Appendix B — Verify and credits

Exact final software source 2ea228ab2218d13c58db87e403297fc739f96437. Report240 records native 218-file export/reimport, 114 Java tests, 38 frontend tests, 331 Postman requests across profiles, actual requirement debugger trace, QR, local V7/V11 restore and one-shot controlled scheduling. These are bounded local reported results, not hosted/independent acceptance or proof of student recording. Read the assignment and disclose outside assistance truthfully; do not automatically certify authorship. Include actual student name in the private final guide only. Record and submit the actual project/video personally. Printed Dec5; owner-reported Canvas Dec4 23:59 remains to verify.

## Northflank read-only preparation

Existing provider account unavailable through ChatGPT connector (plugin search returned no matching plugin); owner-operated dashboard is next. No browser control on affected Windows. Actual product Dockerfile deployment/northflank/Dockerfile blob 1fa6b4763052d69b294b61e10487d63983481035; matching Dockerfile.dockerignore blob 5f1fde31d68f59d95a481fc4b7a9ecf29edd1e19. CI run 46415244531 job 141836152144 logs re-read: root-relative Dockerfile path, --platform linux/amd64, SOURCE_COMMIT build arg, isolated test context, actual CPX ready and Flyway1–11. Dockerfile expects root build context, Java21, Node24, non-root 10001, EXPOSE8085, ENTRYPOINT java -jar /app/app.jar. Source exact application.properties defaults loopback, port 8085, Secure cookie, SMS disabled; old staging setup verified SERVER_ADDRESS=0.0.0.0 and SERVER_FORWARD_HEADERS_STRATEGY=framework were proposed. Target settings (NOT applied): exact product branch/commit, Dockerfile path deployment/northflank/Dockerfile, context /, SOURCE_COMMIT exact SHA, port8085 HTTP via platform HTTPS, one instance subject to existing free quota, secure session cookie (never c1-test in hosted), EXT_SMS_ENABLED=false, EXT_REMINDER_MODE=DISABLED, private EXT_DB_URL/USER/PASSWORD and separate migration settings; use verified internal MySQL8.0 endpoint, no public DB. Never paste secret values into chat. Health path /internal/health/ready is opt-in C1_OPS_HEALTH_ENABLED=true as actual CI, confirm access/security before configuring hosted checks. No guess that current old /api/v2/health endpoints work (prior 401). No actual dashboard, runtime SHA, health, quota or grants verified.

Critical block: CpxCandidateSchema.java b9a6d61fcb60ba629d37558e2c203a9b50ce66bc only permits 127.0.0.1 and confirmed fictional schema naming, UUID and MySQL8.0; cpx-candidate profile validates prepared schema and refuses V7/pending migrations. Do not switch live branch or bypass guard, no direct hosted migration through tunnel trick, no destructive import, no auto bootstrap of existing DB. Separate approved remote migration/restore contract necessary. P0 source docs/deployment/P0_NORTHFLANK_DEMO_POPULATION_2026-11-23.md bcf715d1ddb66c35c19aeb165340cfa25a9ed5ee and Report209 preserve existing owner/org, exact private approved 96-cohort plan, backup and off-host independent restore, security/credential incident gate, separate target authority. No account/DB/service changes or paid resources. Current Northflank docs checked: https://northflank.com/docs/v1/application/getting-started/build-and-deploy-your-code ; https://northflank.com/docs/v1/application/databases-and-persistence/deploy-databases-on-northflank ; https://northflank.com/docs/v1/application/databases-and-persistence/backup-restore-and-import-data. Importing a dump to existing addon may erase user databases; never use as live upgrade.

Next: owner opens https://app.northflank.com/ existing OrgResource project's service Overview and sends screenshot with no secret values (service name, branch, deployed commit, CI/CD switches, port, resource allocation; mask any sensitive IDs/URLs if desired). Then inspect MySQL addon Overview (version, status, backup status, public access off, no connection secrets) and build config. Identify exact running image, reconcile existing resources/permissions, plan compatible authorized maintenance/rollback and upgrade. Do not ask to create new paid resources. Hosting remains separate from academic local guide; no unverified online link in guide. Actual local guide authoring: use manuscript above and Report242 command appendix, retain technical reference privately, exact 121 route definitions intact, render/check page count and layout, clean-export setup, hash, no broad suite absent source change. Both guide authoring and hosted intake remain OPEN.
