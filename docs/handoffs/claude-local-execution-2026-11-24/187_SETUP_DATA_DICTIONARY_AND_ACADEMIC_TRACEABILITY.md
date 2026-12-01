# 187 — Setup, data dictionary, academic traceability and course-first layout
2026-11-29 PHT. Parent 2856439c6d6fccc80b1636b1276fb7860d78dfab. Scope G02/G04/A07/S02/G03: source-bound guide sections and layout contract. Exact frozen A 7f8c0746da18fd54b47f430ac1435ac36e605d67, integrated C 677e98f01e6d067350c1198790210925b2bb1e6f. Reused Reports181/183/184/185/186 authority and actual test evidence; reread setup files, all five A entities and four enums, selected DTO and business logic, actual requirement controller/component and registration. No source changes, new CI, local machine or independent execution.

## G02 — installation and operation guide manuscript
Use only a local disposable or new empty schema under your control. Do not use existing personal/school databases. No real SMS. Separate terminal environments for A and C; never interchange credentials or schema. Do not uninstall existing MySQL because a historical lecture recommends XAMPP. Eclipse with JDT/m2e, Postman, local MySQL client/server and Node needed for source demonstration. Use Node24 (both package.json require >=20.19.0; C documented Node24 and accepted toolchain). Check java -version, javac -version and node --version in the terminal actually used for each edition. Do not use the Java21 compiler for A's course build.

### Course A — build and import
Source: backend/README.md ba0ed2364b5ebee513875e54c06b56755b391fff; docs/PORTABLE_FIRST_RUN.md c1147e3aaa2dd0ce6051202bd0c0e03a72f78b4f; backend/pom.xml 65293736b992e4db708b00b3fe6f52060ae2f787; frontend/package.json 25eb225afa54e617a8b59fbf80cdc66399c54317; frontend/vite.config.ts c19910d27bcb7eebd1319bd15cdf7fd05c2e10af. Preserve the sibling backend/frontend relative layout. In Eclipse use File > Import > General > Existing Projects into Workspace, select extracted backend directory with .project (f82d4eae2747c09eae579db178b28126d3e9f47f); .classpath a8965644d4e4f7b1144f444a938d6ad110d11827 specifies JavaSE-1.8, Maven2 container, source/test/resources and target outputs. Ensure Java8 project JRE and Maven dependency resolution; if needed Maven > Update Project; don't copy source into a blank project or change protected metadata. Eclipse itself may need a newer launcher JDK; project execution/build uses Java8. Actual new Eclipse import/debug not executed in this turn. Use app.SpringBootApp as Java Application debug entry with private process environment; Maven build first to include Hibernate bytecode enhancement and resources. An IDE direct run is not equivalent to the accepted packaged image lazy-load test.
From A source root in PowerShell:
```powershell
Push-Location frontend
npm ci
npm run typecheck
npm test
npm run lint
npm run build
Pop-Location
Push-Location backend
.\mvnw.cmd -B -Pbundle-react-ui clean package
Pop-Location
```
Package command from portable guide; integration tests may require separate ORG_TEST_DB_URL/USER/PASSWORD targeting exact disposable orgresource_test. Do not point those variables at regular demo data; guarded verified build uses clean verify with same profile. Maven bundles ../frontend/dist into static resources and enhances lazy fields. Source JAR backend/target/orgresource-0.1.0-SNAPSHOT.jar; accepted distribution name OrgResource.jar when generated, not yet final professor package. Use actual file path, not historical deliverables folder. Source script scripts/start-portable-demo.ps1 blob68bc6afe54eae3925251d7fa6e97187995fbe575 accepts -JarPath and -PromptForPassword; default root OrgResource.jar else deliverables/COURSE-A/OrgResource.jar, does not auto-find target output. Launcher checks version >=8 (not all newer versions proven compatible), exact numeric loopback URL/schema orgresource, port8080 probe and hidden password; disables reminders, restores modified process variables in finally. This is not robust containment against arbitrary options/races; manually confirm intended local endpoint and new schema, do not pass untrusted URL options.
New empty local MySQL8 InnoDB schema orgresource: CREATE DATABASE orgresource CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; if already exists stop/inspect, do not drop/reset. Create local account orgresource_app at 127.0.0.1 using trusted DB client; grant schema-only SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES; no global admin. Configure ORG_DB_URL='jdbc:mysql://127.0.0.1:3306/orgresource?useSSL=false&serverTimezone=UTC' (adjust actual local port only), ORG_DB_USER='orgresource_app'. From A source root:
```powershell
.\scripts\start-portable-demo.ps1 -JarPath .\backend\target\orgresource-0.1.0-SNAPSHOT.jar -PromptForPassword
```
If using approved release JAR at root, supply .\OrgResource.jar instead. Visit http://127.0.0.1:8080/ and GET http://127.0.0.1:8080/api/departments in Postman, expect JSON list (empty on new DB). Verify SHOW TABLES in orgresource, expected allocation,department,project,resource,resource_requirement. Config blob38af8f97b581e0b15d22578d34482eff6344bdba: ddl-auto update, MySQL57Dialect, open-in-view=false, pool5, server loopback8080, expiry delay1h, reminders DISABLED by default. No remote deployment. For dev only npm run dev inside frontend proxies /api to 8080, listens 127.0.0.1:5173 (strict). No image upload in A React; use current Postman collection. Ctrl+C stops own Java, not DB; restart same settings and observe retained data. Stop Vite separately. Clear process secrets on exit. Do not kill unknown listener. Access denied: verify schema/account/port, not broaden grants; missing JAR: build/explicit path; no reminder is expected in safe launcher. Report184 actual A Java8 build/61 Maven, 104 Newman requests/160 assertions, image bytes, one browser; native launcher and new Eclipse import NOT_RUN.

### Extended C — separate build and runtime
C docs/EXTENDED_C_RELEASE.md d1c72ada576234cfad8ec05ee9a8d3d1d8c26f01; extended/backend/pom.xml 2eb4209e67e974fdc99a3c65d8683c9758b4e294; extended/frontend/README.md 8771744fd452274fe4a8e249604ea49bf10f548a; package.json 98bbadf846495f05b284cac211487336ff059d92; vite.config.ts 6e5c792bcfbfe9954024b117679c698d178d2db6. JDK21, Node24, MySQL8.0.46; PowerShell7.4+ and Git for engineering verifier; CLI Playwright Chromium only if acceptance. Use separate Eclipse workspace, Maven > Existing Maven Projects > extended/backend/pom.xml with Java21 (no tracked C Eclipse metadata). Do not import entire repo recursively as one Java project. C1Application entry. From C repository-shaped source root:
```powershell
Push-Location extended/frontend
npm ci
npm run typecheck
npm test
npm run lint
npm run build
Pop-Location
.\backend\mvnw.cmd -B -f extended/backend/pom.xml clean package
```
C guarded verifier scripts/verify-extended-c1.ps1 blob587ea4d2631623c4325f4ad2da899b297a26b525 lines12,174,411–429 actually uses shared backend/mvnw.cmd and -f extended POM clean verify. The package command above is a source-derived variant, not a newly executed local receipt. Tests require verifier-owned fixture and environment; do not run unguarded acceptance on persistent workspace. C packaging includes wrapper files under backend (package script02d1ecfb41b52ee8b6e9b97dd555ec2879d7c584 line206), output extended/backend/target/extended-backend-0.1.0-SNAPSHOT.jar, release name OrgResource-Extended-C6a-Java21.jar lines254–258. No final package here. For engineering acceptance only, separately approved isolated machine, pwsh -NoProfile -File .\scripts\verify-extended-c1.ps1 -VerifyRecovery; package/pywinpty procedure in release guide, not professor prerequisite. No native full acceptance claim.
Persistent fictional C first run: new empty orgresource_extended_local schema utf8mb4/utf8mb4_0900_ai_ci; separate migration/runtime users and schema-scoped privileges. Provision migration DDL/DML including V3 routine creation/removal, initially use migration identity for first bootstrap on new schema as release guide permits; then narrow runtime to SELECT/INSERT on stock_movement/audit_event, SELECT on flyway_schema_history, SELECT/INSERT/UPDATE/DELETE other application tables. No global privilege. EXT_DB_URL, EXT_DB_USER, EXT_DB_PASSWORD; EXT_DB_MIGRATION_URL/USER/PASSWORD separate; local JDBC URL jdbc:mysql://127.0.0.1:3306/orgresource_extended_local?serverTimezone=UTC. Use protected process environment, no printed secrets. Config4b04be25f2613e95ab49be4a1ed9f6458a06c86c: Flyway enabled, ddl-auto validate, JDBC UTC, pool6, port8085 override EXT_SERVER_PORT, loopback, default secure session cookie, SMS disabled. Set EXT_SMS_ENABLED=false and EXT_REMINDER_MODE=DISABLED. For approved loopback HTTP demo only SPRING_PROFILES_ACTIVE=c1-test (application-c1-test.properties1bf6d526750a9d08c5ac6821c9327bfc72d3a786 switches to ORGSESSION/insecure cookie). Never use this on a hosted/shared interface.
Initial owner only: set EXT_BOOTSTRAP_SLUG/ORG_NAME/USERNAME/DISPLAY_NAME/PASSWORD using fictional values and protected password. Run java -jar <actual C JAR path> --bootstrap in private terminal, no recording of one-time recovery material; protect it and clear bootstrap password afterward. C1Application daef9dbe7e51cbe98b5525d94fa05372566d0abc sets UTC statically, bootstrap uses WebApplicationType.NONE then closes, prints one-time recovery codes. Normal java -jar <actual C JAR path>; release guide also specifies -Duser.timezone=Asia/Manila but source static UTC supersedes default timezone; do not claim Manila JVM timezone. Actual UI time conversion separately G10. If optional fictional encrypted contacts needed, use independent protected 32-byte Base64 EXT_CONTACT_ENCRYPTION_KEY plus key ID; no real contacts or SMS. Open http://127.0.0.1:8085/#/login, sign in and explicitly select organization. GET /api/departments 401 before auth, list after selection (documented expected behavior). Vite dev 5173 strict, proxies numeric loopback C port (EXT_VITE_BACKEND_PORT if changed); cannot run both Vite instances at 5173 simultaneously. Same-origin/CSRF refusal: fresh CSRF and exact origin; never bypass. Flyway/schema mismatch: stop and inspect, never modify V1–V7 or force repair. Ctrl+C own Java, restart same settings; data persists. Stop Vite separately, clear credentials. Report185 actual C Java21/MySQL8.0.46 CI109 Maven/110 Newman/19 browser, distinct fictional recovery; local setup/IDE commands not newly run. G02 VERIFIED_BOUNDED source manuscript.

## G04 — Course A entity relationship diagram and full mapped field dictionary
Logical ERD (four mandatory child-to-parent ManyToOne LAZY FKs; parent can have zero/many children; no inverse @OneToMany fields claimed):
```mermaid
erDiagram
  DEPARTMENT ||--o{ PROJECT : owns
  PROJECT ||--o{ RESOURCE_REQUIREMENT : needs
  RESOURCE ||--o{ RESOURCE_REQUIREMENT : satisfies
  RESOURCE_REQUIREMENT ||--o{ ALLOCATION : receives
```
All five entities use Long id @Id @GeneratedValue(IDENTITY), column id, primary key non-null after persistence. Actual source backend/src/main/java/app/entities/ (five full files reopened). Table below uses Java type/annotation mapping, not an observed SHOW CREATE TABLE output; physical SQL type inferred by Hibernate where unspecified. N=not nullable, Y=nullable. No new schema generation.
| Table.field | Java type | Column | Null | Constraint / meaning |
|---|---|---|---|---|
| department.id | Long | id | N | PK identity |
| department.name | String | name | N | length100 |
| department.nameKey | String | name_key | N | length100, unique uk_department_name_key |
| project.id | Long | id | N | PK identity |
| project.department | Department | department_id | N | FK fk_project_department, LAZY |
| project.name | String | name | N | length100, NotNull |
| project.startAt | LocalDateTime | start_at | N | NotNull |
| project.endAt | LocalDateTime | end_at | N | NotNull |
| resource.id | Long | id | N | PK identity |
| resource.name | String | name | N | length100, NotNull |
| resource.nameKey | String | name_key | N | length100, NotNull, unique uk_resource_name_key |
| resource.type | ResourceType | type | N | enum STRING length20, NotNull |
| resource.totalQuantity | Integer | total_quantity | N | NotNull Min0 |
| resource.imageBytes | byte[] | image_bytes | Y | LAZY Basic, Lob MEDIUMBLOB |
| resource.imageContentType | String | image_content_type | Y | length16 |
| resource_requirement.id | Long | id | N | PK identity |
| resource_requirement.project | Project | project_id | N | FK fk_requirement_project, LAZY |
| resource_requirement.resource | Resource | resource_id | N | FK fk_requirement_resource, LAZY |
| resource_requirement.quantity | Integer | quantity | N | NotNull Min1 |
| allocation.id | Long | id | N | PK identity |
| allocation.requirement | ResourceRequirement | requirement_id | N | FK fk_allocation_requirement, LAZY |
| allocation.quantity | Integer | quantity | N | NotNull Min1 |
| allocation.borrowerName | String | borrower_name | N | length100, NotNull |
| allocation.phoneNumber | String | phone_number | Y | length20, never in read DTO |
| allocation.smsConsent | Boolean | sms_consent | N | NotNull default false in Java |
| allocation.status | AllocationStatus | status | N | enum STRING length20, NotNull default PENDING in Java |
| allocation.createdAt | LocalDateTime | created_at | N | NotNull |
| allocation.approvedAt | LocalDateTime | approved_at | Y | historical approval marker |
| allocation.issuedAt | LocalDateTime | issued_at | Y | custody start |
| allocation.returnedAt | LocalDateTime | returned_at | Y | returned |
| allocation.consumedAt | LocalDateTime | consumed_at | Y | consumed |
| allocation.cancelledAt | LocalDateTime | cancelled_at | Y | cancellation time |
| allocation.cancellationReason | CancellationReason | cancellation_reason | Y | enum STRING length20 |
| allocation.reminderClaimedAt | LocalDateTime | reminder_claimed_at | Y | claim timestamp |
| allocation.reminderOutcome | ReminderOutcome | reminder_outcome | N | enum STRING length24, NotNull default NONE in Java |
| allocation.reminderHttpStatus | Integer | reminder_http_status | Y | provider response status |
| allocation.providerMessageSid | String | provider_message_sid | Y | length64 |
37 mapped fields total (3+5+7+4+18). Unique pair project_id/resource_id uk_requirement_project_resource. Indexes ix_department_name_key, ix_project_department_id, ix_resource_name_key, ix_requirement_project_id, ix_requirement_resource_id, ix_allocation_requirement_id, ix_allocation_status, ix_allocation_created_at. Explicit Java defaults not claimed DB DEFAULT clauses. Source blobs: Department5c36198e2b3883e47e073c47c223584061f0e489, Projectfa3ae4cf42e82592371310560f5977dd65a21ed5, Resource687c28a49d768c5a9c222b02cabb7c410802eefd, Requiremente73f5cca7c35733d123e150bb37b576ad7ba75ba, Allocation54ac4364a6d13778036eb44a82f325b1ed9c2856. ResourceType REUSABLE,CONSUMABLE (0a55a5580058dd9dc758f647ef1539a237077fe9); AllocationStatus PENDING,APPROVED,ISSUED,RETURNED,CONSUMED,CANCELLED (ce586ed3b119940cdaf737efba063e53becf2fe2); CancellationReason USER_REQUEST,EXPIRED (1767021f85ed580ce697069191cde1b514004f49); ReminderOutcome NONE,CLAIMED,SUPPRESSED,SIMULATED,PROVIDER_ACCEPTED,REJECTED,UNKNOWN (3139ce524343992438738a2a0af76aaf95eb0f8a).
DTO/business boundary: ApiDtos4c1223c0cd5f10ba90b50727bd3bc9b4435665c6 positive IDs, quantity1..1000000 for requirement/allocation, resource0..1000000, names1..100 (normalizer trims/collapses whitespace, lowercase Locale.ROOT key, NameNormalizer687aee6755c852128a1987751e765e2b35d55aae); optional phone pattern + nonzero leading digit,7–14 further digits, consent conditional. Project period start/end checks and historical locks in Report186; resource type fixed; expectedTotalQuantity stale update guard. No stored availableQuantity/allocatedQuantity/shortageQuantity/contactPresent/reminderAttempted/expiredPendingCleanup. ResourceComponent ee6da3935ff16a18e29bf560c604792df01f1bcb lines175–186: available = total - effective approved holds - issued custody only for reusable; consumable total already reduced on consume; null SUM handled by caller, reject out-of-bounds. RequirementComponent9e2dd44150711b25d3ae2f7a1c48aec2a89e3c06 lines25–26,84–91,121–124: coverage = issued+returned+consumed+unexpired approved, null zero; shortage max(0, requested-covered) DTO145; pending not coverage. AllocationView contactPresent phone != null line181, reminderAttempted claim != null line192; no raw contact in response. ERD is source manuscript, rendering and final MySQL SHOW CREATE TABLE verification separate. G04 VERIFIED_BOUNDED.

## A07 — unified traceability contract for guide, demo and Software
Source authority Report183 (actual assignment pp1–3/syllabus pp1–6/proposal pp1–12, no new Canvas verification), Report184 original slide/lab/transcript source map, Report186 exact A28 and C93 inventory. This is a single routing crosswalk, not an actual recorded demo. Paths relative to exact A source root unless C. G/D are atomic aliases Report182, later manuscript and final package revalidate. Every row contains teaching concept, exact mechanism, operation or inspection, actual receipt/remaining proof, and guide/scene/Software pointer:
| Authority / concept | Mechanism and demonstration action | Proof / limit | Guide / scene / Software |
|---|---|---|---|
| CLO1 Eclipse setup/debug | backend/.project,.classpath,.settings; import backend; breakpoint RequirementController.create then component.create and inspect IDs/quantity | source exact; fresh IDE import/debug NOT_RUN | G02/G13; D02; backend metadata |
| CLO2 Java project/dependency integration; OOP | backend/pom.xml, Maven wrapper, packages app.entities/repositories/components/rest/dto, constructors, getters, interfaces; inspect dependency container and bundled static build | actual Java8/React CI; entities use field access and protected blank constructors, not claim every class full JavaBean | G02/G03/G04; D02/D03; backend+frontend |
| CLO3 SpringBoot/Jersey/annotations/controller forwarding | app.SpringBootApp, JerseyConfig, RequirementController @Component/@Autowired/@Path/@POST/@Consumes/@Produces; POST /api/requirements | actual A build/MySQL and HTTP suite; exact trace below | G03/G06; D04; backend/src |
| CLO4 Postman HTTP and JSON | postman/OrgResource-Course-A-28-Routes.postman_collection.json, create/list/update/delete/lifecycle; use actual IDs from responses; JSON body/query param, errors | reference28 source parsed, actual separate ordered104 requests/160 assertions; not all reference leaf runs inferred | G06/G12; D04/D05; postman |
| CLO5 JPA/Hibernate/MySQL/cardinality | five app.entities, four ManyToOne LAZY FKs; SHOW TABLES, create requirement, inspect row and guarded delete | actual isolated MySQL tests, fresh demo DB inspect pending | G04/G07/G13; D03/D05; backend entities/config |
| CLO6 repository and JPQL | five repositories, AllocationRepository.findByRequirement_IdAndStatus,sumEffectiveHolds,sumIssuedCustody, sumCoveredQuantity, @Param, locking and transactional component; approve/issue/return and view stock | Report185 exact28 custom declarations, A61 actual; no fabricated bulk @Modifying usage | G05/G07; D03/D05; repositories |
| CLO7 Javax Validation | ApiDtos.CreateRequirement, RequestValidation, invalid quantity0/missing body, ApiExceptionMapper JSON code/message; no changed row | actual A negative suite; specific demo unrecorded | G03/G06/G07; D04; DTO/components/config |
| CLO8 Retrofit/Gson/inter-service communication and scheduling (assignment Twilio) | app/reminders/FakeTwilioTransport,TwilioMessagesApi,TwilioRestTransport and app/components/ReminderScheduler; issued reusable due within24h with fictional consent, loopback simulator form POST/JSON outcome; default off | Report184 exact mechanisms; prior fictional protocol tests, no live SMS/provider delivery, instructor interpretation pending | G08; D06; simulator+backend |
| CLO9 image receive/serve | ResourceController POST /api/resources/{id}/image multipart file; GET same path binary PNG/JPEG; Resource.imageBytes/content type; show actual bytes/response and MySQL persisted image, no A UI uploader | actual R04 image Newman byte/hash fixture; final package/local proof pending; assignment not separately explicit | G09; D07; backend+Postman image fixture |
| CLO10 integrated service, assignment five+ entities, runtime CRUD, useful Ateneo service | Department->Project->Requirement(resource)->Allocation, reusable custody/return and consumable stock, cancel/delete eligible records and refusal; A28, React workspace | actual A61/160/15/1; actual student recording/approval NOT_RUN | G06/G07/G10/G12; D05/D08/D09; all A modules |
| Assignment optional UI bonus | frontend eight hash routes Overview, Allocations, Resource Library, Projects, Requirements, Departments, Reminder Activity, About; demonstrate server-derived state | actual React15 and packaged browser1; no bonus guaranteed | G10; D05/D07; frontend |
| Assignment Part I Word proposal / Part II exported source and real video / Part III final group discussion | original proposal remains distinct; current guide operation/component/entity/repository reference and actual exportable source; student real DB connect/table/record/JSON recording | technical material bounded; no submission, authorship certification, peer review or video fabricated | G15/D10, S02–S08; three-item contract; student checks Canvas |
| Additional course-aligned C functionality | exact 61 primary course-aligned routes per Report186, modern domain variant, inventory receipt/adjust/movements and actual C React workflows | C93 declarations, actual combined C CI109/110/19; not all per-role runtime accepted | G11/G12/G10; D08 representative extension; separate C |
| Additional C enterprise concerns | remaining32 primarily identity/governance/provenance/role-linked/reporting; explicit org selection, tenant/session/CSRF, append-only, recovery/idempotency | actual bounded fictional C receipts; 93 independent IR4, privacy13, native/off-host/rights open | G11/G14; D08 short extension; separate C |
All applicable course mechanisms retained; optional seed/PostConstruct not claimed mandatory or invented. Lecture sample GET/PUT typo vs assignment GET/POST resolved in Report184; no false Spring MVC controller claim. Printed Dec5 2026 not Canvas verified, CLO9/10 assessment label discrepancy retained; rubric not grade promise. A07 VERIFIED_BOUNDED.

## S02 — one navigable software folder, proposed layout contract
Three top-level items remain exactly as Report181: 01 - OrgResource Software/; 02 - OrgResource Project Guide.pdf; 03 - OrgResource Demonstration Script.docx. Within software, two explicitly labeled edition directories (assistant-chosen names, not instructor mandate):
```
01 - OrgResource Software/
  01 - Course Final A/
    backend/          (exact frozen Eclipse project)
    frontend/         (sibling build dependency)
    postman/          (A current collection and environment/fixture)
    scripts/          (only required safe launcher/simulator/support)
    OrgResource.jar   (only if final built verified and rights cleared)
  02 - Extended C/
    backend/          (shared Maven wrapper files ONLY; no A source)
    extended/
      backend/        (Java21 Maven, Flyway V1–V7)
      frontend/       (sibling UI dependency)
    postman/          (current C reference/acceptance as relevant)
    scripts/          (required safe approved support)
    OrgResource-Extended-C6a-Java21.jar (conditional)
```
Names are layout proposal for source projection, not observed final tree; no package, file, Java namespace or protected metadata rename. Required legal notices retained at mandated locations. Keep original module-relative paths so POM copies ../frontend/dist; C root backend wrapper retained for existing scripts. Explicit starting path A/backend import or A root launcher; C separate workspace/database. Do not include stale 26-route collections, original course archive, internal reports/logs/private data/caches, repeated binary, historical proposal as current, or engineering verification as professor necessity. Actual S03 allowlist and dependency closure pending; if a required build script references AGENTS/docs or other internal paths, inspect and use minimal approved separate projection, not delete prerequisites blindly. S02 VERIFIED_BOUNDED for navigation and boundary contract only, not artifact created.

## G03 — architecture and one exact request trace
A app/SpringBootApp.java eb9f0d3e5fbed405fa9c9646aab06a14935a9bce @SpringBootApplication @EnableScheduling starts app; app/config/JerseyConfig.java 0250a62795702370fb91dcf9d6b21008a994db81 @Component @ApplicationPath(/api) explicit registration of five controllers plus ApiExceptionMapper, JacksonFeature, MultiPartFeature. Spring MVC starter supplies static resource handler, not REST controller. Client React/Postman -> HTTP Jersey controller -> typed DTO/RequestValidation -> @Autowired component -> Spring Data repository -> JPA/Hibernate -> MySQL/InnoDB -> DTO -> Jackson JSON response. Show course-style separation instead of raw SQL in REST handler.
Concrete POST /api/requirements (RequirementController blob86fa92814d0cb3a8ff1e6fcc502a8c965b37ab52 lines21–34). Use IDs returned by earlier created project and resource, quantity e.g.2; body {"projectId":<actual positive ID>,"resourceId":<actual positive ID>,"quantity":2} (placeholders not literal JSON). Project not ended and unique pair required. Jackson deserializes CreateRequirement; controller calls requestValidation.validate; RequestValidation7ce4dbb9e146a23dab30feabd82fd18821251b45 lines13–20 rejects null/constraint violations 400; calls component.create(projectId,resourceId,quantity). RequirementComponent9e2dd44150711b25d3ae2f7a1c48aec2a89e3c06 lines34–52 @Transactional READ_COMMITTED, validates range, project and resource pessimistic lockById, missing 404, Philippine clock/end guard409 PROJECT_ENDED, existsByProject_IdAndResource_Id conflict409 DUPLICATE_REQUIREMENT, save(new ResourceRequirement(project,resource,quantity)), view(saved,now). view lines121–124 invokes sumCoveredQuantity with completed statuses + unexpired approved; null->0. ApiDtos RequirementView constructs id,projectId,resourceId,quantity,allocatedQuantity,shortageQuantity; expected new record allocated0/shortage2. HTTP201 response. Follow GET /api/requirements?projectId=<actual ID> (controller37–39 -> component.list54–62); inspect read-only MySQL resource_requirement row via actual generated ID; show validation quantity0 and duplicate pair refusal with no extra row. Expected observations, not new executed request. Reuse actual CI and prior Postman receipts; demo exact fixture D01 later.
C architecture extension: C1Application + explicit C1JerseyConfiguration (Report186); security/session/org boundary before scoped Jersey resources and components/services, Flyway schema validation, separate frontend; no A security claims. Detailed per-role routes G11. G03 VERIFIED_BOUNDED for architecture and exact A request trace; new IDE breakpoint/demonstration NOT_RUN.

## Next
Report187: G02/G04/A07/S02/G03 VERIFIED_BOUNDED (23/69 complete, 46 open). Guide setup, 37-field ERD/dictionary, unified academic map, proposed separate edition layout, actual request trace. Next S03/S04 actual allowlist/comment audit, G06 complete A28 operations, G08/G09 integration/image, G11 C extension and G13 setup/debug; then dependent G07/G10/D tasks. No actual package/render/native/student/independent/rights acceptance. L06 HOLD/no WSL, frozen A/V1–V7/P0 unchanged, no merge/deploy/release.
