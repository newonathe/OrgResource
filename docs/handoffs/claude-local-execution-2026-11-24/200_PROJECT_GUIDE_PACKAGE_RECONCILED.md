# OrgResource Project Guide

Student Organization Resource Planning and Allocation System · CSCI 180.05 Enterprise Systems Programming

**Source-bound manuscript — verified temporary source projection and extracted build, not a released professor package.** Start with Course Final A (Java 8); Extended C (Java 21) is separate. The two editions passed isolated Linux build and bounded runtime smoke in Report199; no final distribution archive or JAR is retained. Use only owned local fictional fixtures. No shared database or real SMS.

OrgResource tracks organizational departments, projects, physical resources, project requirements and allocation requests. It makes demand, available stock, issue/return of reusable resources and consumption of supplies visible. The course implementation uses Jersey REST, Spring components, JSON, JPA/MySQL, Javax Validation, scheduling and Retrofit/Gson; a React UI is available. The separate extension adds authenticated organizational workspaces and stronger operational controls. Neither edition is represented as a verified production service.

**How to read:** Sections 1–10 establish the course implementation and its use; the UI and extension reference follow. Use Postman for controlled HTTP evaluation, then the debugging and troubleshooting sections. The final academic map and endpoint index provide coverage. Observations are expected until reproduced on the delivered package; prior CI results are bounded to their exact tested inputs. The companion demonstration manuscript supplies the student’s rehearsal sequence.

## Contents

1. Quick start
2. Software folder layout
3. Installation, Eclipse and startup
4. Architecture and request flow
5. Course A data model and field dictionary
6. Repository and JPQL reference
7. Course A REST operation reference
8. Business rules and inventory lifecycle
9. Scheduling and external communication
10. Images: HTTP and persistence
11. User interface navigation
12. Extended C endpoint contracts
13. Postman evaluation
14. Database inspection, debugging and restart
15. Troubleshooting and limitations
16. Academic requirements and evidence map
17. Extended C exact endpoint index
18. Source and evidence notes
19. Package path inventory and status

## 1. Quick start

Open the Course Final A directory first, import `backend` into Eclipse with Java 8, build the sibling frontend and backend as shown in section 3, configure a new owned local schema, and launch the built JAR. Visit loopback port 8080, import the 28-route reference and local environment, and inspect the schema with read-only SQL. Do not run the reference collection wholesale or acceptance tests against persistent demo data. For Extended C separately, use Java 21 and a new owned schema; perform explicit offline bootstrap, then normal startup, login and organization selection on loopback port 8085. See sections 2–3 and 13. Exact 291-file source projection and both extracted builds were actually verified in isolated CI (Reports196/199); the final professor delivery, renamed JARs, required rights/notice materials and rendered documents are not yet retained or authorized.

---

## 2. Software folder layout

Three top-level items remain exactly as Report181: 01 - OrgResource Software/; 02 - OrgResource Project Guide.pdf; 03 - OrgResource Demonstration Script.docx. Within software, two explicitly labeled edition directories (assistant-chosen names, not instructor mandate):
```
01 - OrgResource Software/
  01 - Course Final A/
    backend/          (exact frozen Eclipse project)
    frontend/         (sibling build dependency)
    postman/          (A current collection and environment/fixture)
    scripts/          (read-only demo SQL, launcher, guarded A acceptance runner)
    [generated JAR only if separately built, retained and cleared for delivery]
  02 - Extended C/
    backend/          (shared Maven wrapper files ONLY; no A source)
    extended/
      backend/        (Java21 Maven, Flyway V1–V7)
      frontend/       (sibling UI dependency)
    postman/          (current C reference/acceptance as relevant)
    [no scripts directory in verified C source projection]
    [generated JAR only if separately built, retained and cleared for delivery]
```
The source directory layout above matches the temporary verified projection, excluding the bracketed annotations. Its root is `01 - OrgResource Software`; the two other top-level delivery items are still intended, not actual files. No source or metadata rename. A includes the three named scripts; C has only `backend` wrapper files, `extended/backend`, `extended/frontend` and `postman`. No C operator backup or acceptance runner is included. Keep sibling frontend and backend module paths so Maven copies `../frontend/dist` after the build. Excluded original course archives, historical collections unrelated to the A runner, private material and internal engineering files stay in their canonical custody. The older A O1 collection is included solely as a dependency of the guarded A acceptance runner; it is not the current API reference. Existing source notices are preserved byte-for-byte; additional legal materials and distribution rights remain open. Root JAR names are optional future delivery names, not paths present in the source archive. The standalone course simulator is not included; see section 9.

---

## 3. Installation, Eclipse and startup

Use only a local disposable or new empty schema under your control. Do not use existing personal/school databases. No real SMS. Separate terminal environments for A and C; never interchange credentials or schema. Do not uninstall existing MySQL because a historical lecture recommends XAMPP. Eclipse with JDT/m2e, Postman, local MySQL client/server and Node needed for source demonstration. Use Node24 (both package.json require >=20.19.0; C documented Node24 and accepted toolchain). Check java -version, javac -version and node --version in the terminal actually used for each edition. Do not use the Java21 compiler for A's course build.

### Course A — build and import
Repository-only provenance (not included in the projection): backend/README.md ba0ed2364b5ebee513875e54c06b56755b391fff; docs/PORTABLE_FIRST_RUN.md c1147e3aaa2dd0ce6051202bd0c0e03a72f78b4f; included source: backend/pom.xml 65293736b992e4db708b00b3fe6f52060ae2f787; frontend/package.json 25eb225afa54e617a8b59fbf80cdc66399c54317; frontend/vite.config.ts c19910d27bcb7eebd1319bd15cdf7fd05c2e10af. Preserve the sibling backend/frontend relative layout. In Eclipse use File > Import > General > Existing Projects into Workspace, select extracted backend directory with .project (f82d4eae2747c09eae579db178b28126d3e9f47f); .classpath a8965644d4e4f7b1144f444a938d6ad110d11827 specifies JavaSE-1.8, Maven2 container, source/test/resources and target outputs. Ensure Java8 project JRE and Maven dependency resolution; if needed Maven > Update Project; don't copy source into a blank project or change protected metadata. Eclipse itself may need a newer launcher JDK; project execution/build uses Java8. Actual new Eclipse import/debug not executed in this turn. Use app.SpringBootApp as Java Application debug entry with private process environment; Maven build first to include Hibernate bytecode enhancement and resources. An IDE direct run is not equivalent to the accepted packaged image lazy-load test.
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
.\mvnw.cmd -B -Pbundle-react-ui -DskipTests clean package
Pop-Location
```
The extracted CI build used the same Maven profile and -DskipTests under Linux; the PowerShell wrapper form is source-derived, not a native Windows execution receipt. This package-only command compiles tests without executing them. Full integration tests require separate ORG_TEST_DB_URL/USER/PASSWORD targeting exact disposable orgresource_test. Do not point those variables at regular demo data; separate full regression uses clean verify with the same profile. Maven bundles ../frontend/dist into static resources and enhances lazy fields. Source JAR backend/target/orgresource-0.1.0-SNAPSHOT.jar; optional future distribution name OrgResource.jar only after build, retention and rights clearance. Use actual file path, not historical deliverables folder. Source script scripts/start-portable-demo.ps1 blob68bc6afe54eae3925251d7fa6e97187995fbe575 accepts -JarPath and -PromptForPassword; default root OrgResource.jar else historical repository-only deliverables/COURSE-A/OrgResource.jar (not included), does not auto-find target output. Launcher checks version >=8 (not all newer versions proven compatible), exact numeric loopback URL/schema orgresource, port8080 probe and hidden password; disables reminders, restores modified process variables in finally. This is not robust containment against arbitrary options/races; manually confirm intended local endpoint and new schema, do not pass untrusted URL options.
New empty local MySQL8 InnoDB schema orgresource: CREATE DATABASE orgresource CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; if already exists stop/inspect, do not drop/reset. Create local account orgresource_app at 127.0.0.1 using trusted DB client; grant schema-only SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX, REFERENCES; no global admin. Configure ORG_DB_URL='jdbc:mysql://127.0.0.1:3306/orgresource?useSSL=false&serverTimezone=UTC' (adjust actual local port only), ORG_DB_USER='orgresource_app'. From A source root:
```powershell
.\scripts\start-portable-demo.ps1 -JarPath .\backend\target\orgresource-0.1.0-SNAPSHOT.jar -PromptForPassword
```
If using approved release JAR at root, supply .\OrgResource.jar instead. Visit http://127.0.0.1:8080/ and GET http://127.0.0.1:8080/api/departments in Postman, expect JSON list (empty on new DB). Verify SHOW TABLES in orgresource, expected allocation,department,project,resource,resource_requirement. Config blob38af8f97b581e0b15d22578d34482eff6344bdba: ddl-auto update, MySQL57Dialect, open-in-view=false, pool5, server loopback8080, expiry delay1h, reminders DISABLED by default. No remote deployment. For dev only npm run dev inside frontend proxies /api to 8080, listens 127.0.0.1:5173 (strict). No image upload in A React; use current Postman collection. Ctrl+C stops own Java, not DB; restart same settings and observe retained data. Stop Vite separately. Clear process secrets on exit. Do not kill unknown listener. Access denied: verify schema/account/port, not broaden grants; missing JAR: build/explicit path; no reminder is expected in safe launcher. Report184 actual A Java8 build/61 Maven, 104 Newman requests/160 assertions, image bytes, one browser; native launcher and new Eclipse import NOT_RUN.

### Extended C — separate build and runtime
Repository-only provenance (not included in the projection): docs/EXTENDED_C_RELEASE.md d1c72ada576234cfad8ec05ee9a8d3d1d8c26f01; included source: extended/backend/pom.xml 2eb4209e67e974fdc99a3c65d8683c9758b4e294; repository-only excluded provenance: extended/frontend/README.md 8771744fd452274fe4a8e249604ea49bf10f548a; included frontend package.json 98bbadf846495f05b284cac211487336ff059d92; vite.config.ts 6e5c792bcfbfe9954024b117679c698d178d2db6. JDK21, Node24, MySQL8.0.46; PowerShell7.4+ and Git for engineering verifier; CLI Playwright Chromium only if acceptance. Use separate Eclipse workspace, Maven > Existing Maven Projects > extended/backend/pom.xml with Java21 (no tracked C Eclipse metadata). Do not import entire repo recursively as one Java project. C1Application entry. From C repository-shaped source root:
```powershell
Push-Location extended/frontend
npm ci
npm run typecheck
npm test
npm run lint
npm run build
Pop-Location
.\backend\mvnw.cmd -B -f extended/backend/pom.xml -DskipTests clean package
```
The repository-only engineering verifier (not included in the source projection) uses the shared Maven wrapper and the extended POM; its exact provenance is retained in Report195. The above package-only command matches the extracted Linux build's Maven arguments; Windows wrapper execution is not verified. It compiles tests but does not run the full guarded acceptance suite. Output: `extended/backend/target/extended-backend-0.1.0-SNAPSHOT.jar`, generated by this build, not present in the original source archive. Optional future release name: `OrgResource-Extended-C6a-Java21.jar`, not included or authorized here. No instructor requirement to run the excluded engineering verifier or backup scripts; separate operator acceptance remains a distinct gate.
Persistent fictional C first run: new empty orgresource_extended_local schema utf8mb4/utf8mb4_0900_ai_ci; separate migration/runtime users and schema-scoped privileges. Provision migration DDL/DML including V3 routine creation/removal, initially use migration identity for first bootstrap on new schema as release guide permits; then narrow runtime to SELECT/INSERT on stock_movement/audit_event, SELECT on flyway_schema_history, SELECT/INSERT/UPDATE/DELETE other application tables. No global privilege. EXT_DB_URL, EXT_DB_USER, EXT_DB_PASSWORD; EXT_DB_MIGRATION_URL/USER/PASSWORD separate; local JDBC URL jdbc:mysql://127.0.0.1:3306/orgresource_extended_local?serverTimezone=UTC. Use protected process environment, no printed secrets. Config4b04be25f2613e95ab49be4a1ed9f6458a06c86c: Flyway enabled, ddl-auto validate, JDBC UTC, pool6, port8085 override EXT_SERVER_PORT, loopback, default secure session cookie, SMS disabled. Set EXT_SMS_ENABLED=false and EXT_REMINDER_MODE=DISABLED. For approved loopback HTTP demo only SPRING_PROFILES_ACTIVE=c1-test (application-c1-test.properties1bf6d526750a9d08c5ac6821c9327bfc72d3a786 switches to ORGSESSION/insecure cookie). Never use this on a hosted/shared interface.
Initial owner only: set EXT_BOOTSTRAP_SLUG/ORG_NAME/USERNAME/DISPLAY_NAME/PASSWORD using fictional values and protected password. Run java -jar <actual C JAR path> --bootstrap in private terminal, no recording of one-time recovery material; protect it and clear bootstrap password afterward. C1Application daef9dbe7e51cbe98b5525d94fa05372566d0abc sets UTC statically, bootstrap uses WebApplicationType.NONE then closes, prints one-time recovery codes. Normal java -jar <actual C JAR path>; release guide also specifies -Duser.timezone=Asia/Manila but source static UTC supersedes default timezone; do not claim Manila JVM timezone. Actual UI time conversion separately G10. If optional fictional encrypted contacts needed, use independent protected 32-byte Base64 EXT_CONTACT_ENCRYPTION_KEY plus key ID; no real contacts or SMS. Open http://127.0.0.1:8085/#/login, sign in and explicitly select organization. GET /api/departments 401 before auth, list after selection (documented expected behavior). Vite dev 5173 strict, proxies numeric loopback C port (EXT_VITE_BACKEND_PORT if changed); cannot run both Vite instances at 5173 simultaneously. Same-origin/CSRF refusal: fresh CSRF and exact origin; never bypass. Flyway/schema mismatch: stop and inspect, never modify V1–V7 or force repair. Ctrl+C own Java, restart same settings; data persists. Stop Vite separately, clear credentials. Report185 actual C Java21/MySQL8.0.46 CI109 Maven/110 Newman/19 browser, distinct fictional recovery; local setup/IDE commands not newly run.

---

## 4. Architecture and request flow

A app/SpringBootApp.java eb9f0d3e5fbed405fa9c9646aab06a14935a9bce @SpringBootApplication @EnableScheduling starts app; app/config/JerseyConfig.java 0250a62795702370fb91dcf9d6b21008a994db81 @Component @ApplicationPath(/api) explicit registration of five controllers plus ApiExceptionMapper, JacksonFeature, MultiPartFeature. Spring MVC starter supplies static resource handler, not REST controller. Client React/Postman -> HTTP Jersey controller -> typed DTO/RequestValidation -> @Autowired component -> Spring Data repository -> JPA/Hibernate -> MySQL/InnoDB -> DTO -> Jackson JSON response. Show course-style separation instead of raw SQL in REST handler.
Concrete POST /api/requirements (RequirementController blob86fa92814d0cb3a8ff1e6fcc502a8c965b37ab52 lines21–34). Use IDs returned by earlier created project and resource, quantity e.g.2; body {"projectId":<actual positive ID>,"resourceId":<actual positive ID>,"quantity":2} (placeholders not literal JSON). Project not ended and unique pair required. Jackson deserializes CreateRequirement; controller calls requestValidation.validate; RequestValidation7ce4dbb9e146a23dab30feabd82fd18821251b45 lines13–20 rejects null/constraint violations 400; calls component.create(projectId,resourceId,quantity). RequirementComponent9e2dd44150711b25d3ae2f7a1c48aec2a89e3c06 lines34–52 @Transactional READ_COMMITTED, validates range, project and resource pessimistic lockById, missing 404, Philippine clock/end guard409 PROJECT_ENDED, existsByProject_IdAndResource_Id conflict409 DUPLICATE_REQUIREMENT, save(new ResourceRequirement(project,resource,quantity)), view(saved,now). view lines121–124 invokes sumCoveredQuantity with completed statuses + unexpired approved; null->0. ApiDtos RequirementView constructs id,projectId,resourceId,quantity,allocatedQuantity,shortageQuantity; expected new record allocated0/shortage2. HTTP201 response. Follow GET /api/requirements?projectId=<actual ID> (controller37–39 -> component.list54–62); inspect read-only MySQL resource_requirement row via actual generated ID; show validation quantity0 and duplicate pair refusal with no extra row. Expected observations, not new executed request. Reuse actual CI and prior Postman receipts; demo exact fixture D01 later.
C architecture extension: C1Application + explicit C1JerseyConfiguration (Report186); security/session/org boundary before scoped Jersey resources and components/services, Flyway schema validation, separate frontend; no A security claims. Detailed per-role routes G11.

---

## 5. Course A data model and field dictionary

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
DTO/business boundary: ApiDtos4c1223c0cd5f10ba90b50727bd3bc9b4435665c6 positive IDs, quantity1..1000000 for requirement/allocation, resource0..1000000, names1..100 (normalizer trims/collapses whitespace, lowercase Locale.ROOT key, NameNormalizer687aee6755c852128a1987751e765e2b35d55aae); optional phone pattern + nonzero leading digit,7–14 further digits, consent conditional. Project period start/end checks and historical locks in Report186; resource type fixed; expectedTotalQuantity stale update guard. No stored availableQuantity/allocatedQuantity/shortageQuantity/contactPresent/reminderAttempted/expiredPendingCleanup. ResourceComponent ee6da3935ff16a18e29bf560c604792df01f1bcb lines175–186: available = total - effective approved holds - issued custody only for reusable; consumable total already reduced on consume; null SUM handled by caller, reject out-of-bounds. RequirementComponent9e2dd44150711b25d3ae2f7a1c48aec2a89e3c06 lines25–26,84–91,121–124: coverage = issued+returned+consumed+unexpired approved, null zero; shortage max(0, requested-covered) DTO145; pending not coverage. AllocationView contactPresent phone != null line181, reminderAttempted claim != null line192; no raw contact in response. ERD is source manuscript, rendering and final MySQL SHOW CREATE TABLE verification separate.

---

## 6. Repository and JPQL reference

Source frozen 7f8c0746da18fd54b47f430ac1435ac36e605d67, backend/src/main/java/app/repositories/. All five Java interfaces reopened in full; all extend JpaRepository<Entity, Long> with @Repository. 28 custom declarations (1+3+5+5+14); inherited save/findById/findAll/delete are not custom. Derived name properties and explicit JPQL use entity fields, not SQL column names. @Lock PESSIMISTIC_WRITE obtains row lock within caller transaction, not a guarantee on its own. Exact argument types and query semantics below; no new runtime tests, prior A61 and actual CI evidence reused; caller-by-caller method flow is G07, not inferred here.

### DepartmentRepository (blob 98fd0dac4bb784b72b9a0948a3c867e4da94f2bc; full)
- boolean existsByNameKey(String nameKey): existence by normalized key, duplicate check.

### ProjectRepository (c18dbd3c88c57cd3fb04a25b861f13f06111c534; full)
- List<Project> findByDepartment_Id(Long departmentId): related department ID equality.
- boolean existsByDepartment_Id(Long departmentId): existence of related projects.
- Optional<Project> lockById(Long id): SELECT p FROM Project p WHERE p.id = :id; pessimistic write.

### ResourceRepository (3957b3a458ab91f03a239d8ef48665a81e1e835f; full)
- boolean existsByNameKey(String nameKey): key equality.
- boolean existsByNameKeyAndIdNot(String nameKey, Long id): same key and different ID; duplicate check on update.
- List<Resource> findByType(ResourceType type): type equality.
- List<Object[]> findListSummaries(ResourceType type): SELECT r.id,r.name,r.type,r.totalQuantity FROM Resource r WHERE (:type IS NULL OR r.type = :type) ORDER BY r.id; null means no filter, four fields, no image blob.
- Optional<Resource> lockById(Long id): SELECT r FROM Resource r WHERE r.id = :id; pessimistic write.

### ResourceRequirementRepository (a60b062499dcf5ed3a2419e3a613b4254a4a72f9; full)
- List<ResourceRequirement> findByProject_Id(Long projectId): project ID equality.
- boolean existsByProject_Id(Long projectId): project reference check.
- boolean existsByResource_Id(Long resourceId): resource reference check.
- boolean existsByProject_IdAndResource_Id(Long projectId, Long resourceId): paired existence.
- Optional<ResourceRequirement> lockById(Long id): SELECT q FROM ResourceRequirement q WHERE q.id = :id; pessimistic write.

### AllocationRepository (141c259a58b52f56ed83aa0abee4132a64405af7; full)
- List<Allocation> findByRequirement_Id(Long requirementId): requirement ID equality.
- List<Allocation> findByStatus(AllocationStatus status): status equality.
- List<Allocation> findByRequirement_IdAndStatus(Long requirementId, AllocationStatus status): AND of both.
- boolean existsByRequirement_Id(Long requirementId): related allocation existence.
- Optional<Allocation> lockById(Long id): SELECT a FROM Allocation a WHERE a.id = :id; pessimistic write.
- Long countHistoricallyApproved(Long projectId): COUNT(a) where a.requirement.project.id=:projectId AND a.approvedAt IS NOT NULL; historical approval, not just current status.
- Integer maxPendingQuantity(Long requirementId, AllocationStatus pending): MAX(a.quantity) where requirement.id=:requirementId AND status=:pending.
- Long sumCoveredQuantity(Long requirementId, List<AllocationStatus> completedStatuses, AllocationStatus approved, LocalDateTime now): SUM(quantity) by requirement AND (status IN completedStatuses OR (status=approved AND project.endAt>now)); expired approvals excluded even before sweep.
- Long sumEffectiveHolds(Long resourceId, AllocationStatus approved, LocalDateTime now): SUM(quantity) by resource and approved and project.endAt>now.
- Long sumIssuedCustody(Long resourceId, AllocationStatus issued): SUM(quantity) by resource and issued, no time cutoff.
- List<Object[]> sumResourceCommitments(List<Long> resourceIds, AllocationStatus approved, AllocationStatus issued, LocalDateTime now, Collection<AllocationStatus> countedStatuses): resource ID, SUM(CASE approved and endAt>now THEN quantity ELSE 0 END), SUM(CASE issued THEN quantity ELSE 0 END); WHERE resource ID IN resourceIds AND status IN countedStatuses GROUP BY resource ID. Only matching groups emitted.
- List<Long> findExpiredCandidateIds(Collection<AllocationStatus> openStatuses, LocalDateTime now, Pageable pageable): IDs where status IN openStatuses AND project.endAt<=now ORDER BY id; bounded candidate scan.
- List<Long> findReminderCandidateIds(AllocationStatus issued, ResourceType reusable, ReminderOutcome neverAttempted, LocalDateTime now, LocalDateTime within24Hours, Pageable pageable): read-only transaction; IDs where status=issued, resource.type=reusable, smsConsent=true, reminderClaimedAt IS NULL, reminderOutcome=neverAttempted, project.endAt>=now AND endAt<within24Hours; ORDER BY project.endAt,id. Start inclusive, end exclusive, exact parameterized window.
- List<Long> findStaleReminderClaimIds(ReminderOutcome claimed, LocalDateTime cutoff, Pageable pageable): read-only transaction; IDs where reminderOutcome=claimed AND reminderClaimedAt<cutoff ORDER BY reminderClaimedAt,id.
JPQL SUM/MAX may be null with no matching rows; do not describe repository itself as returning zero. COUNT returns count. Parameterized enum lists are caller-defined, do not hardcode undocumented sets in guide. Pageable bounds ID scan, not UI pagination proof. Guide demonstration: show derived nested finder and actual JPQL hold/custody query, then Postman approve/issue/return and inspect state/availability; G07 verifies precise caller arithmetic. No source change or separate test execution.

---

## 7. Course A REST operation reference

Base http://127.0.0.1:8080/api. All IDs are actual positive Long values obtained from successful create responses; not guessed IDs. JSON request Content-Type application/json where a body is specified; otherwise no body required. Read arrays are JSON. Dates LocalDateTime ISO strings interpreted by Philippine clock. Use actual future create dates and wait until start before issue/consume. No authentication in A, loopback only.
Response aliases (actual ApiDtos.java blob4c1223c0cd5f10ba90b50727bd3bc9b4435665c6): D DepartmentView {id,name}; P ProjectView {id,departmentId,name,startAt,endAt}; R ResourceView {id,name,type,totalQuantity,availableQuantity}; V ResourceAvailabilityView {resourceId,availableQuantity}; Q RequirementView {id,projectId,resourceId,quantity,allocatedQuantity,shortageQuantity}; A AllocationView {id,requirementId,quantity,borrowerName,contactPresent,smsConsent,status,createdAt,approvedAt,issuedAt,returnedAt,consumedAt,cancelledAt,cancellationReason,expiredPendingCleanup,reminderAttempted,reminderOutcome}; M MessageView {message}; I ResourceImageUploadView {resourceId,contentType,sizeBytes,sha256}. Nullable lifecycle times and cancellation reason as actual state; no raw phone or provider SID in A. ErrorView {code,message}; create 201; normal reads/updates/transitions/deletes 200. Recognized lock contention 503 RETRY_REQUIRED (reload and retry deliberately); unexpected errors 500 INTERNAL_ERROR; missing resource 404 NOT_FOUND; invalid parameters/body 400 VALIDATION_FAILED where mapped by ApiExceptionMapper ca68a55b1ffda19f0045415dc5e718ae951765be. Do not claim every arbitrary HTTP error has this exact mapping.

Every row maps to the named leaf in postman/OrgResource-Course-A-28-Routes.postman_collection.json blob2619f53ca5df2d245ce0c24f8a5735cead253449. Verified actual collection leaf names/verbs/URLs/body from full JSON, actual controller source and DTO. Paths below relative to /api. Component method belongs to domain named in row. Error column gives material domain-specific refusal; common errors above also apply as appropriate.
| Leaf | Verb/path | Body or filters | Success | Component method | Domain refusal |
|---|---|---|---|---|---|
| D01 | POST /departments | name | 201 D | DepartmentComponent.create(name) | 409 DUPLICATE_NAME |
| D02 | GET /departments | none | 200 D[] | list() | common errors |
| D03 | POST /departments/{id}/update | name | 200 D | update(id,name) | 409 DUPLICATE_NAME |
| D04 | POST /departments/{id}/delete | none | 200 M | delete(id) | 409 DEPENDENCY_EXISTS if projects |
| P01 | POST /projects | departmentId,name,startAt,endAt | 201 P | ProjectComponent.create(departmentId,name,startAt,endAt) | 400 INVALID_PROJECT_PERIOD, missing department404 |
| P02 | GET /projects | optional departmentId | 200 P[] | list(departmentId) | 400 invalid filter |
| P03 | POST /projects/{id}/update | name,startAt,endAt | 200 P | update(id,name,startAt,endAt) | 400 INVALID_PROJECT_PERIOD,409 PROJECT_DATES_LOCKED |
| P04 | POST /projects/{id}/delete | none | 200 M | delete(id) | 409 DEPENDENCY_EXISTS if requirements |
| R01 | POST /resources | name,type,totalQuantity | 201 R | ResourceComponent.create(name,type,totalQuantity) | 409 DUPLICATE_NAME |
| R02 | GET /resources | optional type REUSABLE/CONSUMABLE | 200 R[] | list(type) | invalid enum; aggregate integrity500 |
| R03 | POST /resources/{id}/update | name,totalQuantity,expectedTotalQuantity | 200 R | update(id,name,totalQuantity,expectedTotalQuantity) | 409 STALE_RESOURCE_QUANTITY,DUPLICATE_NAME,QUANTITY_BELOW_COMMITMENTS |
| R04 | POST /resources/{id}/delete | none | 200 M | delete(id) | 409 DEPENDENCY_EXISTS,RESOURCE_NOT_EMPTY |
| R05 | GET /resources/{id}/availability | none | 200 V | getAvailability(id) | missing404, aggregate integrity500 |
| IMAGE-01 | POST /resources/{id}/image | multipart file | 200 I | storeImage(id,bytes,mediaType) | 400 INVALID_IMAGE,413 IMAGE_TOO_LARGE,404 resource |
| IMAGE-02 | GET /resources/{id}/image | none | 200 binary PNG/JPEG | getImage(id) | 404 resource/image |
| Q01 | POST /requirements | projectId,resourceId,quantity | 201 Q | RequirementComponent.create(projectId,resourceId,quantity) | 409 PROJECT_ENDED,DUPLICATE_REQUIREMENT |
| Q02 | GET /requirements | optional projectId | 200 Q[] | list(projectId) | 400 invalid filter |
| Q03 | POST /requirements/{id}/update | quantity | 200 Q | update(id,quantity) | 409 PROJECT_ENDED,QUANTITY_BELOW_COMMITMENTS |
| Q04 | POST /requirements/{id}/delete | none | 200 M | delete(id) | 409 DEPENDENCY_EXISTS if allocation history |
| A01 | POST /allocations | requirementId,quantity,borrowerName,optional phoneNumber/smsConsent | 201 A PENDING | AllocationComponent.create(requirementId,quantity,borrowerName,phoneNumber,smsConsent) | 400 invalid quantity/contact,409 PROJECT_ENDED |
| A02 | GET /allocations | optional requirementId and/or status | 200 A[] | list(requirementId,status) | 400 invalid filter |
| A03 | POST /allocations/{id}/approve | none | 200 A APPROVED | approve(id) | 409 INVALID_ALLOCATION_STATE,PROJECT_ENDED,REQUIREMENT_ALREADY_COVERED,INSUFFICIENT_STOCK |
| A04 | POST /allocations/{id}/issue | none | 200 A ISSUED | issue(id) | 409 INVALID_ALLOCATION_STATE,RESOURCE_TYPE_MISMATCH,OUTSIDE_PROJECT_PERIOD |
| A05 | POST /allocations/{id}/return | none | 200 A RETURNED | returnItems(id) | 409 INVALID_ALLOCATION_STATE,RESOURCE_TYPE_MISMATCH |
| A06 | POST /allocations/{id}/consume | none | 200 A CONSUMED | consume(id) | 409 INVALID_ALLOCATION_STATE,RESOURCE_TYPE_MISMATCH,OUTSIDE_PROJECT_PERIOD,INSUFFICIENT_STOCK |
| A07 | POST /allocations/{id}/cancel | none | 200 A CANCELLED | cancel(id) | 409 INVALID_ALLOCATION_STATE |
| A08 | POST /allocations/{id}/delete | none | 200 M | delete(id) | 409 HISTORY_PROTECTED,INVALID_ALLOCATION_STATE |
| A09 | POST /allocations/{id}/revoke-sms-consent | none | 200 A with consent false/contact absent | revokeSmsConsent(id) | common errors |
Source controllers under backend/src/main/java/app/rest/controllers: Department7d06633870126f236378f7e8562495886277896c lines28–53; Project32c5cdcb8b359fb32694982743156ce9e32e3298 lines28–54; Resourcee969349eaa9ad269c3e08b86861d5537d073d9e2 lines36–103; Requirement86fa92814d0cb3a8ff1e6fcc502a8c965b37ab52 lines29–54; Allocation4de30eb24d2f894611380d1c177a1becc7709180 lines28–83. Components under app/components: Department83b0d3b95e47bce6ead00dba82925522edbbb682 lines20–64; Project4a871f7aa19620a99338a34e7c85d93c452059bc lines29–99; Resourceee6da3935ff16a18e29bf560c604792df01f1bcb lines34–218; Requirement9e2dd44150711b25d3ae2f7a1c48aec2a89e3c06 lines35–136; Allocation35703258964f54eea45828c5549b99d6379b4af3 lines41–342. Names normalized and length1–100, quantity0..1000000 resource and 1..1000000 requirement/allocation, type fixed, optional phone E.164-like + nonzero first digit then7–14 digits, use fictional only. See Report187 dictionary and Report185 query catalogue. No partial/damaged return input, no arbitrary status write, no department change on project update.
Reference collection is not an ordered runner: do not run mutually exclusive transitions or delete live records. Import Course-A-Local environment; baseUrl without /api for reference collection. Collection pre-request generates run tag/future dates; create response IDs; imageFile absolute tracked synthetic fixture. Use separate fictional records for return/consume/cancel/delete. Actual ordered scripts/run-api-acceptance.ps1 blob7d617b11954750975a6345b9e7f2f45eb5fed5a6 probes loopback but cannot itself prove test schema; operator verifies isolated orgresource_test before any write. Newman6.2.3 via npm exec, O1/O3/department update/O4-O5/O14/image suites, one-second O4 delay; no legacy environment IDs. Actual combined run46176848139 job141077374168 104 requests/160 assertions zero failures (Report184), not equivalent to running all reference leaves in this order.

---

## 8. Business rules and inventory lifecycle

All paths relative to A/backend/src/main/java/app. Exact components:
- DepartmentComponent 83b0d3b95e47bce6ead00dba82925522edbbb682 lines20–63: create normalizes trimmed/collapsed name and lowercase key, checks unique, saves and maps DTO; list findAll/read-only; update positive ID, find, duplicate only if changed normalized key, saveAndFlush; delete findById and existsByDepartment_Id dependency guard, physical delete. Delete does not explicitly call positive-ID validator (do not promise exact invalid-ID behavior beyond mapper). Database uniqueness/FK safeguards remain.
- ProjectComponent 4a871f7aa19620a99338a34e7c85d93c452059bc lines29–99: validate end>start and creation start strictly future, resolve Department, save; list optional positive departmentId filter; update locks project READ_COMMITTED, normalizes name, checks period, only when dates change requires future start then historical approval count zero, saveAndFlush. Name-only update with unchanged dates permitted even after start; no department reassignment. Ordering of guards matters: past start on changed dates gives400 before historical approval409. Delete locks, rejects existing requirements, deletes and flushes. ClockConfiguration46e9959d01affff4d421d66e77e7a1ff20d45736 Clock.system(Asia/Manila), not browser timezone or arbitrary UTC date strings.
- ResourceComponent ee6da3935ff16a18e29bf560c604792df01f1bcb lines34–218: create name/type/total0..1000000, duplicate nameKey, save; list read-only scalar projections and grouped commitments with one sampled now, default zero sums, no image bytes serialized; availability read-only uses actual totals and two sums. Update READ_COMMITTED lock resource, validate expected/current total equality (stale409 even for rename), normalized name uniqueness, new total must cover current holds plus issued custody if reusable; saveAndFlush. Type fixed. Delete lock, require no requirements and total=0, delete and flush. Image separate Report188/G09; store/get not altering stock. Aggregate overflow or negative availability is an internal error, not clamped to zero. This is an academic resource-total model, not append-only ledger.
- RequirementComponent9e2dd44150711b25d3ae2f7a1c48aec2a89e3c06 lines35–136: create validates1..1000000, locks Project then Resource, requires not ended, unique pair project/resource, save and calculate coverage. List optional positive project filter, read-only. Update READ_COMMITTED find initial parents, lock Project -> Resource -> Requirement, require end>now, quantity >= max(coverage, largest PENDING single quantity) not sum of pending requests; saveAndFlush. No parent change. Delete locks same parents and requirement, refuses any Allocation history regardless status, physical delete and flush. Coverage calculation uses sumCoveredQuantity; null0.
- AllocationComponent35703258964f54eea45828c5549b99d6379b4af3 lines41–342: create validates requirementId, quantity1..1000000, borrowerName, consent optional false and valid E.164-like destination if true; stores no phone if consent false. Find initial Requirement, lock Project -> Resource -> Requirement and refresh/check parent IDs; require not ended, quantity<=requirement total (not remaining shortage yet), persist PENDING. Pending doesn't reserve stock and aggregate pending may exceed demand. List optional positive requirementId and status, exact four finder paths, read-only. For lifecycle mutation lockAllocation resolves initial parents, locks Project -> Resource -> Requirement -> Allocation, refreshes locked rows and rechecks relation IDs, READ_COMMITTED; lockProject/resource refresh. approve100–128 requires PENDING, end>now, approvedAt null, requested <= remaining coverage demand and <= available stock; save APPROVED/approvedAt. issue130–143 requires APPROVED reusable and active period start<=now<end, sets ISSUED/issuedAt, no physical decrement. return145–157 requires ISSUED reusable, no active-window restriction, whole usable batch, sets RETURNED/returnedAt; total unchanged. consume159–180 requires APPROVED consumable and active period, check physical total, subtract once/saveAndFlush resource then CONSUMED/time/saveAndFlush allocation in same transaction. cancel182–195 only PENDING/APPROVED, sets CANCELLED/time, USER_REQUEST if end>now else EXPIRED, historical approval retained. delete197–209 refuses approvedAt!=null (including later cancelled/returned/consumed), only never-approved pending/cancelled may physically delete. revoke212–222 locks allocation only, refresh, false consent/null contact, unchanged stock/status; repeat succeeds. expire224–239 same lock order, only pending/approved whose end<=now, mark CANCELLED/EXPIRED; issued never auto-returned. View expiredPendingCleanup true for open state whose end<=now, reminderAttempted derived from claim time. Report188 reminder scan, separate transactions and no live send; revocation not guaranteed to recall in-flight HTTP.
 
### Authoritative arithmetic and lifecycle
AllocationRepository141c259a58b52f56ed83aa0abee4132a64405af7 lines30–102: H=sum quantity APPROVED with project.endAt>now across resource; I=sum ISSUED across resource regardless project time; C=sum ISSUED,RETURNED,CONSUMED plus unexpired APPROVED for a requirement; null aggregates zero. Reusable availability T-H-I; consumable T-H; coverage C; shortage max(0,Q-C); remaining demand Q-C. Pending no hold/no coverage. Return restores reusable availability, coverage retained; consume reduces T by allocated quantity while removing approved hold, so availability unchanged at transition. Cancel approved removes effective hold and coverage if not already expired. Expired open allocation excluded from effective holds/coverage even before scheduler physically cancels. No reservation overlap planner, no partial/defective returns, no arbitrary state setter, no negative stock clamp, no durable idempotency ledger in A. A05/G04/G05/G06/G08/G09 cross-reference Reports185–188.
State graph: PENDING -> APPROVED -> ISSUED -> RETURNED (reusable); PENDING -> APPROVED -> CONSUMED (consumable); PENDING/APPROVED -> CANCELLED (manual or expiry). Delete only never-approved PENDING/CANCELLED; no transition out of terminal statuses. Consent revoke independent of lifecycle. Active project period inclusive start/exclusive end; approval may precede start, return may follow end. Date changes guarded by historical approvedAt.
Transaction proof boundary: actual run46176848139 job141077374168 logs658 repository1/0/0/0,696 AllocationLifecycleMySqlTest5/0/0/0,728 RequirementComponentTest8/0/0/0,766 ResourceListAggregationMySqlTest1/0/0/0,786 Maven61/0/0/0. Exact test source names: AllocationLifecycleMySqlTest309751b62d6906e0c513b743fa3082b17da0b2f8 lines91 real lifecycle,147 concurrent approval vs stock/demand/project/requirement edits,213 injected failure after resource flush rollback both rows,254 scheduled expiry/no auto-return,294 expiry race manual cancellation/consumption. AllocationRepositoryMySqlTest416f0893f0a09bd854a00b860dffe85a3acae0f9 line47 exclusive end; ResourceListAggregationMySqlTestfc4e1255339926a5ad7cb311d628b0d6310b68c9 line84 grouped aggregation boundary; RequirementComponentTest418172374c378c13d4167ad860fcd85271da3d19 lines73–168 eight unit cases. Distinguish unit tests from real MySQL. O4/O5 collection2aa16dee16c33614dd54f7c766b059d0a2d4d87d 27 ordered requests actual prior CI lines1655–1661 27 assertions zero failures. Source reviewed, relevant prior actual results reused; no new execution.

---

## 9. Scheduling and external communication

app/SpringBootApp @EnableScheduling. Separate expiry and reminder schedulers: ExpiryScheduler aabca73facb5304a11a9f970d1fa8f1c5010c70d fixed delay3600000ms default, batch100, queries PENDING/APPROVED with project.endAt<=now, rechecks in AllocationComponent.expireIfEligible and marks CANCELLED/EXPIRED. Effective holds exclude expired APPROVED even before scan; ISSUED custody not automatically returned. ReminderScheduler d55aa54a28276073fb3e848e9c8de40f43125c41 scanUpcomingReturns fixed delay3600000, batch100, disabled returns immediately; candidate query ISSUED reusable, smsConsent=true, unclaimed, outcome NONE, endAt>=now and <now+24h. Recovery fixed delay60000, staleAfterSeconds300 default; reconcileStaleClaims marks old CLAIMED UNKNOWN even when scan disabled. No automatic resend. Config ReminderConfiguration b948970d5adefc05de1c69281b56bbb2115f29e6 chooses DISABLED/FAKE_TWILIO/TWILIO_VIRTUAL; invalid mode fails startup. ReminderComponent 01dae9fddaddb835d74883bc2a5fbd829500ba6d claimOne short READ_COMMITTED transaction locks and refreshes row, rechecks window/consent and destination, sets durable CLAIMED/time; invalid destination SUPPRESSED no claim. prepareForDispatch fresh lock rechecks, may SUPPRESS, commits before network. Actual message includes due date and return coordination, not proposal's resource name/quantity. ReminderDispatcher187d321360124a5610ddef477dd58b3bba017ee5 dispatchOne calls claim -> prepare -> transport.send outside claim transaction -> recordOutcome freshly locked, only reminder fields. Uncertain failure UNKNOWN; late result cannot overwrite non-CLAIMED. Revocation clears consent and phone; pre-send recheck protects observed revocation, but cannot promise recall after dispatch begins.
FAKE_TWILIO base property ORGRESOURCE_FAKE_TWILIO_BASE_URL default http://127.0.0.1:9997/ and fake service SID configured, client FakeTwilioApi9af43c5f094d3031466904bd839a2c694557bfd9 @FormUrlEncoded @POST fake_twilio/send, fields To,MessagingServiceSid,Body with dummy Basic header. FakeTwilioTransport be7eee3fa9d70412ee52c1575cf86cb2ff2d2af4 Retrofit.Builder/GsonConverterFactory, synchronous Call.execute, 5/10/10/15s connect/read/write/call limits, retryOnConnectionFailure(false), Gson fromJson reply; matching accepted status/destination/body/service SID and length-bounded optional SID -> SIMULATED; 4xx/rejected response -> REJECTED; ambiguous failure, malformed response -> UNKNOWN. Actual fake transport validates loopback base but does NOT explicitly disable redirects (unlike official adapter). Earlier backend README broad redirect claim must be qualified. Use trusted controlled loopback test fixture only; no untrusted endpoint, no external traffic. Frozen code unchanged, flag for separate review/rights/security task; no exploit or proof of egress claimed.
TWILIO_VIRTUAL separate official protocol TwilioMessagesApi a25595ec8c44b1545ea352d48b5f7507b3bf8a76 POST 2010-04-01/Accounts/{accountSid}/Messages.json, form From,To,Body and Basic header; TwilioRestTransport f977516ce2ad58bea8e7341fb8a5a6e083e71b6b validates official HTTPS or loopback, no userinfo/query/fragment, exact SID format, disables redirects/retries; 2xx with valid SM SID => PROVIDER_ACCEPTED (not delivery), 4xx REJECTED, otherwise UNKNOWN. Environment settings ORGRESOURCE_TWILIO_BASE_URL/ACCOUNT_SID/AUTH_TOKEN/FROM_NUMBER are private and not needed for normal demo. Do not enable live provider.
Demonstration safe route: show scheduler code and actual isolated loopback protocol test, not claim external course simulator is packaged. FakeTwilioTransportTest dd8494bf701cb3c85a956f62706a0233d9997c37 lines38–51 starts/stops JDK HttpServer on ephemeral 127.0.0.1 port, lines55–95 verifies form/auth and SIMULATED/REJECTED/UNKNOWN; from A/backend Java8 run .\mvnw.cmd -B -Dtest=FakeTwilioTransportTest,TwilioRestTransportTest test (source-derived focused command not newly run). Actual lifecycle test ReminderLifecycleMySqlTest ce6d8f4963a6b163633823594959745ba218ccaf uses @MockBean transport (line70), verifies one claim, consent suppression/stale recovery/concurrency and exclusive24h on isolated MySQL; do not claim integrated real HTTP in that mock test. Run only in guarded test environment. CI61 includes these tests per prior actual receipt; no new recorded demo. Separate course FakeTwilio server not found in frozen tree by filename; original restricted archive not redistributed. S03/D06 must distinguish test-only loopback fixture from any approved standalone simulator; if a live scheduler-to-server demonstration required, use separately authorized verified fixture or disclose gap, not invent server.

---

## 10. Images: HTTP and persistence

Use A current reference IMAGE-01/02 or separate postman/OrgResource-Course-A-Image-HTTP.postman_collection.json f27b53a5e80ef5fe9edfa9e80845218d54759631. Separate collection creates zero-stock fictional Resource, POST multipart, GET raw image, delete own fixture. Tracked postman/fixtures/academic-demo-image.png, use absolute path in Postman file field. No raw private photos. ResourceController uploadImage lines68–91 consumes multipart/form-data, FormDataParam file, rejects missing/media type, reads bounded stream and closes. ResourceImageSupport cb87a51e44d742cdda26df263e1841ac41f7d4f7 full: max2097152 bytes, only PNG/JPEG matching declared media type/signature/end marker, ImageIO reader format/positive width-height, max16777216 pixels, actual decode; invalid400 INVALID_IMAGE, oversized413 IMAGE_TOO_LARGE. ResourceComponent storeImage lines84–95 READ_COMMITTED transaction, positive ID, pessimistic lock, 404 missing, validate, set imageBytes/contentType, saveAndFlush; return metadata SHA256 lower hex. Existing image can be replaced; no separate sixth entity. Resource.imageBytes @Basic LAZY @Lob MEDIUMBLOB, nullable contentType length16; Maven enhancement and scalar resource list avoid ordinary BLOB load. getImage lines97–106 read-only findById/getImageBytes, 404 if absent; Controller92–101 returns exact validated bytes with media type, Cache-Control no-store/no-cache/must-revalidate, Pragma no-cache, X-Content-Type-Options nosniff. No base64 image in JSON. A React no upload workflow; use Postman.
Steps: create new Resource totalQuantity0 and capture ID; GET image before upload expected404; POST file and check resourceId/contentType/sizeBytes/sha256; GET same image and save response locally, compare SHA256 via Get-FileHash -Algorithm SHA256 on original and saved response; compare read-only SELECT id,image_content_type,OCTET_LENGTH(image_bytes),SHA2(image_bytes,256) FROM resource WHERE id=<actual ID>; expected exact size/hash. Use separate invalid fixture for mismatched type/oversize tests, confirm existing valid image unchanged after refusal. Delete own zero-stock unreferenced fixture if desired, no direct DB mutation. Actual ResourceImageHttpMySqlTest3b2081c12ae519d303a281b51043d6eac139d98a lines85–183 real HTTP/MySQL contract, exact bytes/hash and lazy initialization; prior CI Report184 actual standalone R04 image Newman/hash receipt and Maven61. Expected manual steps not newly executed.

---

## 11. User interface navigation

### Course A: single local workspace
Open loopback8080 packaged app after Report187 startup. HashRouter routes from App.tsx7f3d86e90d603c5b13dd955c0152baba630e28f8 lines19–27; shell AcademicShell7e4a0b05eef9382f1b75201a6fdad4137ee64e62 lines7–11. Workspace Overview, Allocations, Resource Library, Projects; Organization Requirements, Departments; System Reminders, About. Mobile primary links Overview/Allocations/Resources/Projects; use remaining navigation for other pages. No login, tenant picker, role enforcement, durable operation receipt or image uploader in A. Use fictional local data. UI labels below exact from source, expected values Report190, not observed anew.
| Route / screen | Practical instructions / visible state | Source and ranges |
|---|---|---|
| #/ Overview | Refresh overview; read live snapshot time (Philippine time), inventory capacity per resource, active/upcoming Projects and recent Allocation batches; links to resource/project/allocation pages. Loads five domain GETs. Empty/error/loading distinct, retry relevant read. | pages/OverviewPage.tsx 00d382c8fb3819f79881cfacf7a33216ef6d8013 lines50–52,85–142 |
| #/departments Departments | Department name -> Add department, Search departments, Refresh, Edit -> Save changes, Delete -> confirm only unreferenced; new server-confirmed row appears. | DepartmentsPage fb85f207c1180ae49a97d230a4de69c0cd026e54 lines24–67,78–125 |
| #/projects Projects | Create a project: Department, Project name, Starts/Ends Philippine time (datetime-local step1), Create project. Future start and later end required. Search, Department, Period filters; Details shows Requirements/history, Edit name/dates under server rules, Delete with dependency refusal. Do not change dates after historical approval; check actual active period before issue. | ProjectsPage 78a8b1b3e0e92f07f6e1e64c3db40c3160826a1d lines46–61,83–110,126–193 |
| #/resources Resource Library | New resource: name, Reusable or Consumable, Initial total quantity, Add resource. Filter by type/search; open record detail for current availability. Edit name/total with current expectedTotalQuantity; stale response requires review and explicit save. Delete disabled if total>0, server checks dependencies. No image control; Postman image route separate. | ResourcesPage123dc2760653498ad778174a3ee076e3c9a10668 lines36–103,113–185 |
| #/requirements Requirements | Add a requirement: choose actual Project and Resource, quantity, Add requirement. Project filter/search, inspect coverage and shortage. Edit quantity only, parent links fixed; delete only if no allocation history. | RequirementsPage be7d0177b2c1c2a120cba62fb921e72bc90504b9 lines30–77,87–137 |
| #/allocations Allocations | Request a resource: choose Project Requirement, Quantity requested, Borrower name fictional, leave consent unchecked for main demo; optional fictional simulator test contact only. Submit request -> PENDING; filter Status/Requirement, Refresh all data. Approve request, Issue batch, Record usable return, Consume batch, Cancel request, Delete request as eligible. Confirm modal; Details lifecycle and consent redacted. Withdraw consent shown if consent/contact present. | AllocationsPage781d4b16499770ddf3340397f583c2670d3b0737 lines12–28,65–120,136–209 |
| #/reminders Reminder Activity | Refresh; return window approaching, overdue issued batches, all issued reusable batches; outcome label is backend record, not live-send button. With default disabled expect no attempt for new fixture, not failed SMS. | RemindersPage510bbb6bebc0e1d1af858c9693b082707f4a23b0 lines24–67 |
| #/about About OrgResource | Read five connected records, whole-batch lifecycle, inventory meanings, local prototype boundaries, short demo route. Not an extra domain/API. | AboutPage48adbf9fe8251108b245df7155b5e269d0ce3b87 lines15–40 |
A UI domain.ts feb0ea1b95251d5f08a11cb9a17b89740c8cf5db lines43–63: pending approve/cancel/never-approved delete; approved reusable issue/cancel, consumable consume/cancel; issued reusable return; cancelled never-approved delete; terminal returned/consumed no lifecycle actions. UI action availability not authority: dates and stock server verified; missing requirement/resource disables actions; expired open state banner. A client.ts2e49a4188675be26abe2659a1b95b05e72121bc2 lines22–82 and96–149 uses same-origin /api, GET/POST JSON. Recognized definitive POST errors 400/404/409 only with nonempty code/message; uncertain network/response/other status -> POST_OUTCOME_UNCERTAIN, do not blindly retry or assume success, refresh and review actual records. GET retry possible; no fabricated zero values. A image routes are intentionally not in this UI client. Report188 exact A28 API, Report190 state arithmetic, D05 below.

### Extended C: secure selected organization, separate from A
Open loopback8085 in separately provisioned Java21/MySQL8 workspace (Report187). App.tsx8b5249431706a0c5fb5322d62ee8c45e8e8fc641 lines20–68,75–165: public GET /api/v2/demo/metadata classification before AuthProvider/session restoration; malformed/unavailable classification fails closed, retry limited to public GET with 12s per request and 120s startup budget. Accept ordinary metadata only exact synthetic=false and null notice/datasetId/demonstrationAsOf, or valid synthetic disclosure; do not bypass. Login screen, explicit active organization selection, re-key workspace on org ID change. Shell6aee2069e6485f1d14a263bca9de0d424df9b333 lines10–22,53–63,100–126: role-sensitive navigation and organization switch. AuthContext266427ca6ee939b3750809a86af7d7ab7e13bd12, AuthScreens e78d985448eaa070fab336c086c3f6619b8f8ac9 selected handlers/controls. Roles OWNER,ADMIN,CUSTODIAN,LEAD,MEMBER from api/extended.ts2ec1c504b0b13e58f5b74951d8171441a60404e0 line34. UI visibility is not a complete authorization matrix; server policy, active tenant and target object remain authoritative. 
| Route / screen | Actual source-derived workflow | UI access distinction |
|---|---|---|
| #/login Welcome back | Sign in using provisioned fictional account; no public self-signup. Select organization when prompted, verify role/workspace before action. | Pre-auth; no tenant data until selected |
| #/recover Reset access | One-time recovery code + new password, same response for valid/invalid codes. Private owner/operator only, never record code. | Pre-auth |
| #/invite Redeem invitation | Bearer token; account creation if unauthenticated, join if signed in; one-time codes private. | Pre/post-auth; do not film credentials |
| Organization picker | Choose active organization from available memberships; search if >8; switch via shell selector, verify active workspace changes. | Authenticated, explicit selection |
| #/ Overview | Server snapshot, resource preview first5, calendar up to10, recent5 only when authorized; Refresh overview; no unsupported extrapolation. | All active roles; activity preview OWNER/ADMIN/CUSTODIAN |
| #/departments | Create/edit/delete only owner/admin; read/search/paging others. | OWNER/ADMIN manage |
| #/projects | Create/edit/delete course-compatible screen, actual dates, details; history only if allowed. | OWNER/ADMIN manage; OWNER/ADMIN/CUSTODIAN history |
| #/requirements | Add/edit/delete course-compatible requirement; coverage/shortage, paging; read-only others. | OWNER/ADMIN manage |
| #/resources Resource Library | Create/edit/delete (zero stock, dependencies), search/type/paging, detail availability, resource image preview, upload PNG/JPEG max2MiB and confirm removal. Stock detail Receive additional units -> Record receipt; Correct physical total -> Record adjustment; current ETag, unique operation/idempotency identity, movement history, receipt recovery. | OWNER/CUSTODIAN manage stock/library; others read, server checks |
| #/allocations | Filter/page, details/status. Request create through compatibility API owner/admin. Lifecycle buttons owner/custodian; fetch current ETag and use modern transition with operation identity. Uncertain result -> Recover operation receipt; safe retry same original identity only if permitted. | OWNER/ADMIN/CUSTODIAN view; OWNER/ADMIN create; OWNER/CUSTODIAN lifecycle controls |
| #/project-work Project work | Open available Project; edit details/delete within allowed scope; assign/clear eligible lead only owner/admin UI; add/update/delete Project Requirements, Request resource -> select eligible linked borrower (required reusable), quantity -> Save linked request; Project Allocations, canCancel/canDelete flags, check saved change receipt. LEAD sees assigned projects only. | OWNER/ADMIN/LEAD route; server rechecks scope |
| #/borrowed My borrowed resources | Paginated linked Allocations of signed-in membership; withdraw own consent when granted; saved receipt flow. | All active roles, own linked records only |
| #/reminders Reminder Activity | Upcoming/overdue/current page issued reusable records; refresh. Not global count or delivery proof. | OWNER/ADMIN/CUSTODIAN |
| #/account Account and security | Interface motion switch, account details, password change, recovery rotation, disable account; private sensitive/destructive actions not professor demo. | Own account |
| #/governance Members and access | Membership page, role select, suspend, create invitation, owner transfer/clear or recipient accept workflow; private bearer tokens and recovery material never filmed. | OWNER/ADMIN route, operation-specific checks |
| #/activity Activity | Recorded governance events and permanent inventory movements, Newest events, paging/retry; not universal audit coverage. | OWNER/ADMIN |
| #/exports Exports | Dataset Resources/Stock movements/Audit records; format CSV spreadsheet or JSON; Download export; redacted limit1000 rows/4MiB; verify actual local file and no sensitive data before showing. | OWNER/ADMIN |
| #/about | Shared academic About module (identical blob A); describes five-domain academic prototype, not full Extended C security/ledger scope. | All active roles |
C exact page refs (all under extended/frontend/src/pages): OverviewPage f6fe1e85a0ef12e67c068b1922c5dd21697f3855 lines9–97; DepartmentsPage3b750be898baf024d3034dc503a4e87c8cdae047 lines8–136; ProjectsPage54c2f4b452a0b042247a512202c98564300c0028 lines15–232; RequirementsPage3267d1deafcdd9011150543ea76f9c89383b1d03 lines12–142; ResourcesPage342fc063dde2c5d562eae51bf08fa5bc9766c551 lines19–20,99–129,155–228,286–419; AllocationsPage82d91855e5ab52e6d96c0be8e4dd8687675a9a0d lines38–43,99,120–161,174–254; ProjectWorkPages01706cb216cf20d006717b12c62030efe68b0e78 lines37–80,111–144,150–263; RemindersPage22e394362fb30792e74cf8c5df4a1aa1e964fdc9 lines43–77; ReportingPages42f2c3c0f1b7cbc215bad3d0d252dfad8c688f7d lines6–58,72–121; AboutPage48adbf9fe8251108b245df7155b5e269d0ce3b87. AuthScreens login13–38, recover40–71, invite72–126, picker127–158, account159–196, governance197–283. Exact client api/extended.ts lines13,57–113 and api/project-work.ts27403d55ceb90c3bb16eb01e890e5f4494725887 lines34–80. Source C domain75b0e838733e4bc3a625d86f934748b92288be50 lines43–77; includes DISPATCHING, KEY_UNAVAILABLE, INVALID_CONTACT outcome labels, not A's simpler status set. 
C practical operator-safe scenario: owner logs in and explicitly selects fictional org, creates department and future project, resources/requirements; optional approved separate fictional lead assignment and linked borrower workflow; stock receipt or adjustment only after inspecting detail, never fake operation result; test receipt recovery with existing confirmed operation UUID (do not induce live transport failure); role test using separate authorized fictional membership; show actual read-only Activity and optional redacted export. No change roles/suspend/disable/transfer/recovery during recording unless separately planned and authorized, no secret or private import. UI does not expose every C93 operation; full endpoint reference G11 pending. No claim that C role controls imply complete independent 93-route security review. 
Error handling: source C allocation transition lines135–161 uses current ETag and unique identity, 412 stale refresh, uncertain block subsequent actions until receipt review; 404 receipt not yet visible != proof noncommit; 409 IDEMPOTENCY_KEY_EXPIRED do not repeat, reconcile. Resource receipt distinction permanent movement vs temporary action. Refresh and review server state before next write; no broad permission or schema changes. Login/classification errors stop protected access; no bypass.  Prior actual C38 React and19 packaged browser / A15 React and1 browser from Report185 bounded, not proof each role/screen/manual action tested.

---

## 12. Extended C endpoint contracts

Base http://127.0.0.1:8085, /api prefix included in all HTTP paths below. Java21, MySQL8, Flyway V1–V7 untouched. Five core domains retain scoped relationships, public IDs/version fields (Report186/187 exact entities); membership/organization/account/session/credential/recovery/invitation/ownership, append-only stock_movement and audit_event, idempotency_key, image/contact/reminder and provenance extensions are additional persistence concepts, not extra course-required entities. C compatibility DTOs differ from A and use explicit tenant context. Resource and Allocation views add publicId; timestamps strings, contact redacted. C uses numeric IDs for compatibility, UUIDs for most org-qualified modern operations (v2 department exception numeric). Keep separate databases and fixtures. C1Component21c8c61562a99809a7d24179da6776c4f2764a8d delegates to C1Service e6ec35d3b326c85e5dd48c47e2a2453804ffdc92, stock mutations to InventoryService1884c60e2137663d8aab1e15b82242624fe3a38f. No claim Spring Boot4/Jakarta edition is the course Java8 implementation.

### Authentication, scopes, version and error contracts
C1SecurityConfiguration9cfd7c2ff04f9e29f92d99aa36230f4dbf571b8c: Spring Session JDBC 1800s inactivity, default HttpOnly Secure SameSite=Lax __Host-ORGSESSION; isolated loopback c1-test profile only ORGSESSION insecure cookie, never hosted. BCrypt11, session ID changes on login, session CSRF header X-CSRF-TOKEN. Public API exceptions are GET auth/csrf, POST auth/login/recover, POST invitations/redeem and GET demo/metadata (filter matcher permits auth paths; REST verbs constrain). Other API requires authentication; every unsafe API request including login needs exact Origin scheme/host/port and CSRF. C1SameOriginFilter0048ac6cd808c0da0d4b5a11ecadceb31acdb184 rejects missing/mismatched origin403 ORIGIN_INVALID. Do not bypass these controls. C1OrganizationContext7946d4ee5ee539c412da338603b7b33dd6bbb567: active account, current credential version, active membership, frozen org mutation409 ORG_FROZEN. Compatibility/workspace routes require selected session org (409 ORG_CONTEXT_REQUIRED); explicit org path routes verify path membership. IMPORTANT distinction: not every path route requires active selection equality; InventoryService lockPathOrganization lines910–928 resolves path org and active membership directly, ProjectWorkComponent readScope uses requirePathOrganization, governance uses path member; ReportingComponent explicitly requires path equals selected org. Guide always selects matching org before demo, do not state universal selected-org equality backend rule. Cross-tenant object IDs refused by scope checks; unauthorized role403, hidden missing/foreign404, unauthenticated401. Independent93 remains open.
IdentityDtos d1648808e477c8ba88eff5da0fe111d9ed1a8d73; C1HttpResponses12910d22b6cef217422838c1406cc7fdfbedd021: modern successful JSON usually {data,requestId}, X-Request-ID, no-store; C1ApiExceptionMapper56da17c6ccf10d46a0183eb3337acfa75905fe5a v2 errors {code,message,requestId}, legacy application errors {code,message}; security filter errors may differ, do not generalize all errors. Logout/disable204 empty, exports raw file, image raw bytes, v2/csrf and v2/departments direct DTO exceptions to envelope. For versioned routes use actual returned ETag strong quoted "vN" (or version from actual DTO where applicable). Missing428 PRECONDITION_REQUIRED, stale412 STALE_VERSION; invalid400 INVALID_ETAG inventory vs IF_MATCH_INVALID governance. For operation routes require random Idempotency-Key (>=128 bits entropy, syntax22–200 URL-safe chars) plus operationId UUID; preserve original key/body/precondition for retry of SAME logical operation only. New intended operation new unique identity. Missing/invalid400; changed binding409 IDEMPOTENCY_KEY_REUSED; expired receipt409 IDEMPOTENCY_KEY_EXPIRED. Never retry physical change with fresh key because response uncertain. Permanent movement fact recoverable after temporary 24h HTTP receipt; receipt404 not proof of noncommit. Role/actor/object checks apply to receipts. No automatic retries of mutation. Source InventoryService lines197–290,755–802,930–1032,1119–1163; exact response variants below.

### 28 compatibility routes (all actual individual rows in Report186 CSV)
Numeric selected-org IDs; use request fields as Report188 A except C DTOs (ApiDtos d8e979ff8add5f61261e76f25fad0c1739510b55) and actual role/ledger differences. Direct JSON DTO/list, creates201, normal200, errors as above. All routes are GET or POST, no DELETE verb. D/P/Q manage OWNER/ADMIN; resources and stock lifecycle OWNER/CUSTODIAN; allocation creation OWNER/ADMIN, allocation reads OWNER/ADMIN/CUSTODIAN. Basic D/P/R/Q lists available to active selected member. 
- DepartmentResource5c208241b38bf7e1e6a3a18adf6ef9047d314fa3 lines22–34: POST /api/departments {name} -> DepartmentView{id,name}; GET same -> array; POST /api/departments/{id}/update {name} -> view; POST /delete -> MessageView{message}.
- ProjectResource0bf7c8a64a2c88b011bb3ca5f6eedb756cc76afe lines23–36: POST /api/projects {departmentId,name,startAt,endAt} -> ProjectView{id,departmentId,name,startAt,endAt}; GET same optional departmentId -> array; POST /{id}/update {name,startAt,endAt} -> view; POST /{id}/delete -> message. Business clock Manila, dates future and history guards; no parent reassignment.
- ResourceResource6c1021f5427af3f279e777e84e389d31bda3d66e lines29–71: POST /api/resources {name,type,totalQuantity} -> ResourceView{id,publicId,name,type,totalQuantity,availableQuantity}; GET same optional type -> array; POST /{id}/update {name,totalQuantity,expectedTotalQuantity} -> view; POST /{id}/delete -> message; GET /{id}/availability -> {resourceId,availableQuantity}; POST /{id}/image multipart file -> {resourceId,contentType,sizeBytes,sha256}; GET /{id}/image -> raw PNG/JPEG with no-store/nosniff. Deletion additionally refuses stored image and stock movement history (not just stock0). Legacy initial/adjust/issue/return/consume produce ledger movements where applicable; never assume A deletion rules identical.
- ResourceRequirementResource970b86dd957aa4b0ea29f5ab6deca729dce1ad64 lines23–36: POST /api/requirements {projectId,resourceId,quantity} -> RequirementView{id,projectId,resourceId,quantity,allocatedQuantity,shortageQuantity}; GET same optional projectId -> array; POST /{id}/update {quantity} -> view; POST /{id}/delete -> message. Scoped parent lookup and history guard.
- AllocationResource0a92530f10a0bfd1d832149cd3e1470c98a8359e lines26–69: POST /api/allocations {requirementId,quantity,borrowerName,optional phoneNumber,smsConsent} -> AllocationView (A fields plus publicId); GET same optional requirementId/status -> array; POST /{id}/approve, /issue, /return, /consume, /cancel, /revoke-sms-consent -> AllocationView; POST /{id}/delete -> message. Bodyless transitions; internal operation IDs generated by server for legacy operations, not modern client idempotency promise. Legacy borrowerName is not membership linking. No raw phone. Consent/contact ciphertext only; no live SMS. 
All 28 delegate via C1Component, C1Service exact lines66–435, InventoryService lines100–356. Stock integrity verifies sum(delta_total)=physical total, sum(delta_issued)=issued custody for reusable, zero issued for consumable, available T-H-I reusable/T-H consumable, invariant failure refused, not clamped. Movement kinds INITIAL/RECEIPT/ADJUST/ISSUE/RETURN/CONSUME; approval/cancel change holds, not physical movement. Version/receipt and ledger conservation belong to C, not A. C protected historical record and no direct SQL modifications. 

### 22 identity/governance/provenance operations
Prefix /api/v2. E=modern envelope, V=ETag also, M=message, all POST require Origin/CSRF even preauth. Operator-only actions are reference, not performed for professor demo. 
| Verb/path (relative to /api/v2) | Input | Success | Scope |
|---|---|---|---|
| GET /auth/csrf | none | 200 E {csrfToken} | public session setup |
| POST /auth/login | username,password | 200 E {session,csrfToken} | public, throttle429, invalid401 |
| POST /auth/recover | username,oneTimeCode,newPassword | 200 E M generic | private recovery, no validity disclosure |
| POST /auth/logout | none | 204 | authenticated, invalidate session |
| GET /session | none | 200 E SessionView | authenticated own |
| GET /orgs | none | 200 E OrganizationView[] | authenticated memberships |
| POST /session/active-org | organizationId UUID | 200 E SessionView | active membership |
| GET /account | none | 200 E AccountView | own account |
| POST /account/password | currentPassword,newPassword | 200 E M | own, revoke prior sessions, rotate CSRF |
| POST /account/recovery-codes/rotate | currentPassword | 200 E {codes} | private one-time material |
| POST /account/disable | currentPassword | 204 | private, irreversible/revokes sessions |
| POST /invitations/redeem | bearerToken; username,password,displayName for new account | 201 E new /200 E existing InvitationRedemption | private single-use invite, throttle |
| GET /orgs/{orgId}/members | limit default50 clamped1..100,cursor membership UUID | 200 E MemberPage | OWNER/ADMIN path membership |
| POST /orgs/{orgId}/invitations | role | 201 E V InvitationView | OWNER may grant nonowner, ADMIN not ADMIN/OWNER |
| POST /orgs/{orgId}/invitations/{invitationId}/revoke | If-Match | 200 E V InvitationView | grant authority, active invite |
| POST /orgs/{orgId}/members/{memberId}/role | role,If-Match | 200 E V GovernanceMemberView | owner/admin, owner target protected, admin cannot grant/change admin |
| POST /orgs/{orgId}/members/{memberId}/suspend | If-Match | 200 E V GovernanceMemberView | owner/admin, no self/owner, admin not admin |
| POST /orgs/{orgId}/transfer-ownership | toMembershipId,currentPassword | 201 E V TransferView | owner to active admin |
| POST /orgs/{orgId}/accept-transfer | transferId,If-Match | 200 E V TransferView | designated active admin recipient |
| POST /orgs/{orgId}/transfers/{transferId}/revoke | If-Match | 200 E V TransferView | original owner |
| GET /demo/metadata | none | 200 E Metadata | public, malformed cohort503 |
| GET /csrf | none | 200 direct {token} | authenticated legacy v2 alias; prefer auth/csrf |
Sources C1AuthResource26e8558775d2934f96fb15c3500bce854cb5b4cf lines40–86; C1SessionResource75689c04c2bbcd58511c0533abc7ea8f0a25bb41 lines41–99; C1InvitationResource1917b4aa6a7749f46ab53d0136ccc8423781ed6c lines41–66; C1GovernanceResourceeb40444969e13b87190ec2f293906a9f8dfce8f7 lines38–125; C1GovernanceService657a40c1c8d4e47873dcf9a9dc898387f77ca130 lines49–226,296–346; C1SessionService60ded261321d7b3ae0ab14c9b1b8447503bb109d lines65–120; DemoMetadataResourcef177bd6d5ea738c6773122f93e22c841ccec34cf line20; DemoProvenancea1c81da8d7931c12e07dacac1339b8151e63b3bc: metadata {synthetic,datasetId,demonstrationAsOf,notice}, untagged ordinary null fields, inconsistent tagged cohort fails closed503, not an assertion that fictional local data is real. Never import private IR4 or operator provenance data. V2DepartmentResourcec919d3cfc5d2b9395523fd347d5dd9cc95193d8a lines24–37. DTO fields IdentityDtos record definitions: SessionView accountId/displayName/activeOrgId/memberships; OrganizationView id/slug/displayName/role; AccountView id/username/displayName/status; GovernanceMemberView id/displayName/role/status/version; MemberPage items/nextCursor; InvitationView id/organizationId/role/status/expiresAt/version/bearerToken (one-time private); TransferView id/organizationId/fromMembershipId/toMembershipId/status/expiresAt/acceptedAt/version; InvitationRedemption organizationId/membershipId/role/newAccount/recoveryCodes/session/csrfToken. Do not record token/codes/account passwords/session cookies.

### 2 direct department variants and 6 workspace read operations
V2DepartmentResource: GET /api/v2/departments/{id} numeric ->200 direct DepartmentView; POST /api/v2/departments {name}->201 direct DepartmentView; selected org; owner/admin create. WorkspacePageResource da4c7b91e92af4f1ae679a3e742047b4175ab18b lines26–68, C1Service447–585:
- GET /api/v2/workspace/overview -> E WorkspaceOverview (sampledAt, department count, active project count, resource counts, shortage count, resourcePreview first5, calendarPreview up to10, allocationSummary recent5/status counts only owner/admin/custodian; null for lead/member).
- GET /api/v2/workspace/departments search; /projects departmentId/search/period; /resources type/search; /requirements projectId/search; /allocations requirementId/projectId/status. Each GET200 E WorkspacePage{items,nextCursor}; limit default50 range1..100, cursor exact returned string, same org/filter; allocation page limited owner/admin/custodian. Other lists active selected member, foreign filter IDs refused where service checks. WorkspaceProjectView adds departmentName, WorkspaceRequirementView adds projectName/resourceName/resourceType/projectStartAt/projectEndAt, WorkspaceAllocationView nested requirement. WorkspacePageWindow dd7ff32292b93f02da6e585180dcbafe6a8e4868 scope hash and ID cursor (not cryptographic authorization token), invalid400, mismatch404. Do not fabricate cursor or transfer across filters.

### 24 InventoryResource endpoints and 8 ProjectWorkResource endpoints
Prefix U=/api/v2/orgs/{organizationId} (UUID). All require authenticated active path membership, no frozen mutations. Table scope shorthand S=OWNER/CUSTODIAN; W=OWNER/ADMIN/LEAD (assigned project for LEAD); R=OWNER/ADMIN/CUSTODIAN/LEAD (assigned project for LEAD); M=OWNER/ADMIN. Member own linked borrower only. E/V as above; K=Idempotency-Key, O=operationId UUID in JSON, T=If-Match. Explicit path scope not necessarily selected-org equality. Page cursor string or UUID after as indicated. Default limit50, range1..100. 
| Verb/path relative U | Input | Success | Scope |
|---|---|---|---|
| GET /projects/{projectId} | none | 200 E V ProjectAccessView | R |
| POST /projects/{projectId}/lead-assignment | O,leadMembershipId nullable,K,T | 200 E V ProjectAccessView | M, eligible active LEAD |
| GET /borrowers | projectId,limit,cursor,search | 200 E page BorrowerOption | R, scoped |
| GET /projects/{projectId}/allocations | limit,cursor | 200 E page ProjectAllocationView | R |
| GET /projects/{projectId}/lead-options | limit,cursor,search | 200 E page BorrowerOption | M |
| POST /allocations | O,requirementId,quantity,optional borrowerMembershipId,K | 201 E V LinkedAllocationView | W; reusable borrower mandatory |
| GET /borrowed-allocations | limit,cursor | 200 E page BorrowedView | own linked |
| GET /borrowed-allocations/{allocationId} | none | 200 E V BorrowedView | own linked |
| POST /borrowed-allocations/{allocationId}/revoke-sms-consent | O,K,T | 200 E V BorrowedView | own linked |
| POST /allocations/{allocationId}/delete | T | 200 E M | W, LEAD own request, never-approved only |
| POST /resources/{resourceId}/receive | O,quantity,K,T | 201 E V OperationView | S |
| POST /resources/{resourceId}/adjust | O,newTotalQuantity,K,T | 200 E V OperationView | S |
| GET /resources/{resourceId}/movements | limit,after UUID | 200 E MovementPage | S |
| GET /operations/{operationId} | none | 200 E movement/operation/original receipt data | S or originating authorized scoped actor depending route |
| POST /allocations/{allocationId}/approve | O,K,T | 200 E V OperationView | S |
| POST /allocations/{allocationId}/issue | O,K,T | 200 E V OperationView | S |
| POST /allocations/{allocationId}/return | O,K,T | 200 E V OperationView | S |
| POST /allocations/{allocationId}/consume | O,K,T | 200 E V OperationView | S |
| POST /allocations/{allocationId}/cancel | O,K,T | 200 E V OperationView or AllocationChangeView | S or assigned LEAD own pending request |
| GET /resources/{resourceId} | none | 200 E V ResourceState | S |
| POST /resources/{resourceId}/image/delete | T | 200 E V ResourceState | S |
| GET /resources | limit,after UUID | 200 E ResourcePage | S |
| GET /allocations/{allocationId} | none | 200 E V AllocationState | R (LEAD assigned) |
| GET /allocations | limit,after UUID | 200 E AllocationPage | S |
| GET /projects | limit,cursor | 200 E page ProjectAccessView | R |
| POST /projects/{projectId}/update | name,startAt,endAt,T | 200 E V ProjectAccessView | W |
| POST /projects/{projectId}/delete | T | 200 E M | W, dependency guard |
| GET /requirements | projectId UUID optional,limit,cursor | 200 E page RequirementView | R |
| GET /requirements/{requirementId} | none | 200 E V RequirementView | R |
| POST /requirements | projectId/resourceId UUID,quantity | 201 E V RequirementView | W |
| POST /requirements/{requirementId}/update | quantity,T | 200 E V RequirementView | W |
| POST /requirements/{requirementId}/delete | T | 200 E M | W |
InventoryResource78ba4be1819c3d1d4c8bf0c1decd7eae10769dee lines41–285 full, ProjectWorkResource17a15b0e69c5a0f8b85ef27d0e9592fbc2581762 lines38–119 full, ProjectWorkComponentc4a9ec441cbfd9b240292aa204b0d8bb62269309 lines47–179 full. InventoryService1884c60e2137663d8aab1e15b82242624fe3a38f selected exact methods/guards lines197–290,373–802,910–928,1119–1163,1200–1212. Linked allocation snapshots account display name, requires active borrower in org, records requestedBy and borrower membership, default consent false; no freeform phone/body for this endpoint. Lead assignment strict two fields operationId/leadMembershipId, clear with null; version and idempotency. Project work update unknown fields rejected; body IDs UUIDs and quantity range1..1m. 
DTO aliases (InventoryDtos9bec5ad34e97a963c9da1d028024b02dfa85fe43 full): ResourceState id/name/type/totalQuantity/availableQuantity/version; AllocationState id/resourceId/status/quantity/version; OperationView operationId/action/resourceId/allocationId/allocationStatus/quantity/totalQuantity/availableQuantity/version; MovementView id/operationId/allocationId/kind/quantity/deltaTotal/deltaIssued/occurredAt; MovementReceipt operationId/resourceId/allocationId/kind/quantity/deltaTotal/deltaIssued/occurredAt; pages items/nextCursor. ProjectAccessView id/name/startAt/endAt/leadMembershipId/version; BorrowerOption membershipId/displayName; LinkedAllocationView id/requirementId/borrowerMembershipId/borrowerNameSnapshot/quantity/status/version; BorrowedView id/projectName/resourceName/quantity/status/createdAt/approvedAt/issuedAt/returnedAt/consumedAt/cancelledAt/smsConsent/version; AllocationChangeView id/quantity/status/version; ProjectAllocationView id/requirementId/resourceName/borrowerNameSnapshot/quantity/status/version/canCancel/canDelete; modern RequirementView id/projectId/resourceId/projectName/resourceName/resourceType/quantity/allocatedQuantity/shortageQuantity/version. Use actual response, not assumed version. No new full semantic authorization oracle executed.
 
### 3 reporting operations
ReportingResource30d27fd715ac95b27515e5458ea9cf68b19cacf6 lines35–60, ReportingComponentaa32a66ce0fcd2cae1ead8b41e6b95d32e966ffe lines76–155: U GET /audit, GET /activity (limit default50 1..100,cursor returned string) ->200 E EventPage items/nextCursor. Audit recorded audit only, activity merges recorded audit and movements. U POST /exports body exactly {format:CSV or TENANT_JSON,dataset:RESOURCES/MOVEMENTS/AUDIT} ->200 raw CSV or JSON attachment; request <=1024 bytes, strict unknown/duplicate/trailing rejection, <=1000 rows and 4MiB, no-store/nosniff, X-Export-Schema-Version/X-Exported-At, synthetic provenance label where applicable. OWNER/ADMIN with explicit selected org equals path. Export read-only, not DB backup, excludes secrets/contact and unrelated datasets; do not show private data. Invalid request400; too-large refused. 
Totals 28+22+2+6+24+8+3=93. Existing CSV exact method/path list retained, no new invented routes; 15 REST classes reviewed. Scope is source-bound teaching/reference, not complete independent adversarial authorization matrix.

---

## 13. Postman evaluation

A use http://127.0.0.1:8080 (no /api in baseUrl), import current A28 reference + Course-A-Local environment, use actual IDs from201 and current resource expectedTotalQuantity. A28 reference not sequential runner; use Report190 fictional scenario and Report188 guide. Separate ordered A acceptance script only guarded disposable orgresource_test; never run against demo/persistent DB; actual previous104 requests160 assertions. A tracked PNG fixture set imageFile to absolute local path, not personal photo. When using C, new workspace and separate collection/env/cookie jar; no A IDs reused.
C import postman/OrgResource-Extended-C3-28-Operations.postman_collection.json e6c61a10adbfa54a140c493d97b48b36b6c56e39, postman/OrgResource-Extended-C6a-Reporting.postman_collection.json 0c21fd2a53f1b6a25517a492708bbd0850440b84, postman/OrgResource-Extended-C3-Local.postman_environment.json 2a8de54592d85869400b4ec98ca4e0e668dc5839. Environment baseUrl numeric loopback8085 explicitly verify/set, username/password blank initially, imagePath blank set actual absolute tracked fixture. Enter fictional owner credentials only private session; never export populated environment, screenshots/logs/cookies/CSRF or recovery material. Use fresh isolated owner with exactly one intended org: existing C3 AUTH03 selects first returned org automatically, not a robust arbitrary multi-org selector. Confirm actual returned org before AUTH04; stop if multiple/wrong. Reporting collection also capture org from reply; inspect target before select. C3 pre-request script uses baseUrl Origin + X-CSRF-TOKEN for POST, Accept PNG/JPEG for image GET; no independent loopback regex in collection (reporting has regex); manually verify before sending. No live endpoint. Cookie jar enabled; GET auth/csrf -> save data.csrfToken; POST login with private credentials -> data.csrfToken rotates; GET orgs -> actual UUID; POST active-org -> select; GET fresh CSRF -> use for all writes. Use same exact origin, no trailing slash, numeric host; no Basic Auth or disabling filter. 
C3 ordered48 requests: AUTH01–05, PREP01–06 (workflow department/project, consumable resource/requirement, empty resource/requirement), D01–04, P01–04, R01–03/stale/refused delete/R05, IMAGE01–02, Q01–03, A01/A02 combined/status-only/requirement-only, approve/issue/refused delete/return/revoke, Q04 refusal, consumable create/approve/consume, cancel create/cancel/eligible delete, eligible requirement/resource delete. Captured numeric variables workflowDepartmentId/workflowProjectId/consumableResourceId/consumableRequirementId/emptyResourceId/emptyRequirementId/deleteDepartmentId/deleteProjectId/reusableResourceId/mainRequirementId/mainAllocationId/consumableAllocationId/cancelAllocationId, imageSha256/imageSizeBytes, runTag. Clear generated variables on fresh run; no stale runTag or dates/IDs. C3 pre-request creates activeProjectStart now+30s (Manila), other project dates +2/+5 days and edit +3/+6 days. Do not click issue before accepted active start; use actual run timing; prior CI runner delay and isolated fixture, not guaranteed GUI run timing. Do not automatically run 48 requests against persistent owner data; use approved disposable verification target. C3 R03 expected12 total/available distinct from main Course A illustrative8/20. C3 image test checks digest metadata and safe headers, not itself a full binary equality oracle; exact prior isolated image test evidence separate. C3 statuses known from collection; negative stale/refused deletion409; report errors without reusing mutations blindly.
Reporting12 requests: auth5, bounded audit limit1, activity25, invalid cursor400, CSV resources200, JSON audit200, JSON movements200, invalid dataset400. Uses same env, valid OWNER/ADMIN, reads/synchronous export only, Origin/CSRF on POST. Never publish exports with actual user data. No modern mutation runner in these two collections; G11 reference covers 93 endpoints, actual C3+C6a 60 requests cover compatibility + reporting + selected auth only. For manual modern safe demonstration: GET actual selected resource via U /resources/{publicId}, store ETag, generate fresh UUID operationId and separate random UUID key (>=128-bit random source recommended, UUID v4 has 122 random bits so use 16+ cryptographically random bytes base64url instead for >=128 bits), POST receive with quantity2 and original If-Match, verify returned state and movement, GET operations/{operationId}, no intentionally dropped response. If replay tested in guarded disposable run, use exact same body/key/precondition, verify no second movement and same effect; stale If-Match test distinct fresh operation on same owned fixture only. This is proposed manual procedure, not new execution. No real SMS, sensitive destructive identity routes reference only. 
Actual combined job141077374230 run46176848139 log lines904 C1IdentityAcceptanceTest84/0/0/0;908 Maven109/0/0/0;1793 C3 48 requests0 failed;1799 90 assertions0 failed;1874 reporting12 requests0 failed;1880 20 assertions0 failed. Report185 actual terminal CI and browser receipts retained.

---

## 14. Database inspection, debugging and restart

Source scripts/course-a-demo.sql 91201567923391cf5c4de5e958d7f5a0d93a3aa4 full read: read-only SELECT DATABASE(), SHOW TABLES, information_schema engines/FKs, UNION row counts, joins and latest5 fictional records; excludes borrower names/phone/provider IDs. It does not select schema or guard execution: select new local orgresource in trusted DB client; run SELECT DATABASE() first and stop if mismatch; confirm no shared/personal DB, then run remaining file. Expected five tables InnoDB, four FK relationships; counts depend on actual demo. Do not show actual names/contacts; use fictional fixtures only. To inspect a new requirement from G03, SELECT id,project_id,resource_id,quantity FROM resource_requirement WHERE id=<actual returned ID>; use actual ID numeric replacement. For allocation and resource comparison use read-only SELECT id,requirement_id,quantity,status FROM allocation WHERE requirement_id=<actual ID> and SELECT id,type,total_quantity FROM resource WHERE id=<actual ID>; compare server-derived availability/coverage per Report185/187, not stored columns. No direct data updates, resets, or broad SELECT *.
Debugger: import A backend per Report187, Java8 project, set breakpoint RequirementController.create line30/31 (validation/delegation), RequirementComponent.create line37/39 (quantity/project lock), line48/50 duplicate/save, view line122; Debug As Java Application app.SpringBootApp with private process DB settings (disable reminders); stop packaged Java first to avoid8080 conflict. Send Postman valid request with real demo IDs, step through DTO and @Autowired component and repository call, inspect IDs/quantity not credentials/contact, resume to HTTP201, read-only SQL confirms row. Invalid quantity request stops validation, expected400 and no added row; duplicate valid pair409. Breakpoints are proposed exact source lines not observed IDE runtime. Prefer packaged Maven build for actual image enhancement. Do not leave transactions paused long; resume/stop owned debugger on failure. Ctrl+C own Java/terminate own debug launch, leave MySQL, restart packaged JAR same schema, GET same existing project/requirement and verify persisted rows. Do not claim identical process identity or native restart evidence from source alone. Actual prior CI A separate isolated DB evidence retained, manual local Eclipse/debug/restart not newly run. Historical repository-only (not packaged) docs/COURSE_A_FINAL_DEMO_GUIDE.md 48bdbd6038400c24c68a59ec533cc51e403d26f6 old five-minute flow has future-project immediate issue pitfall; wait until actual project start or use tested controlled fixture, D01 resolves timing. No invented grading duration.

---

## 15. Troubleshooting and limitations

| Symptom | Safe diagnosis / recovery |
|---|---|
| Java or Maven fails | Verify edition-specific java -version and Eclipse JRE, actual Maven wrapper/POM, working directory. Inspect first actual error; don't silently upgrade frozen source or mix A/C. |
| React assets missing | Build sibling frontend using pinned lockfile and compatible Node; verify dist and correct Maven profile. No generated cache/old JAR substitution. |
| Port8080/8085 occupied | Identify owned process, stop only owned process or use documented configured port; align URL, don't kill other services. |
| MySQL connect/table failure | Confirm disposable local schema, host/port/user permissions and app config privately, SELECT DATABASE() before writes, never reset shared DB; C Flyway validation failure stop, no repair/checksum edits. |
| Project creation/issue rejected | Check Manila time, future creation start and end>start, active inclusive start/exclusive end before issue/consume. Do not change system clock/database directly. |
| 400/404/409 A errors | Check actual JSON/ID/pair, dependency/state/stock/history; validate through GET. No blind POST replay, refresh and review on uncertainty. |
| C 401/403/409 scope | Verify session, intended org, membership, Origin and CSRF; no role escalation or bypass. Auth/metadata failure stop. |
| C 428/412 | Fetch current version and inspect state. Do not automatically resubmit a physical change; uncertain prior result first recover receipt. |
| C uncertain/expired receipt | Preserve original operation identity; check movement/receipt, 404 may still commit, 409 expired means reconcile, not new-key repeat. |
| Image refusal | Actual synthetic PNG/JPEG <=2MiB and <=16,777,216 decoded pixels, multipart file with correct type. Verify previous bytes unchanged; no user/private photos. |
| Reminder not sent | Default DISABLED intentional; check due/issued/reusable/consent/claim status, protocol tests on trusted loopback, no real SMS. Fake transport redirect qualification Report188; standalone simulator availability/rights unresolved. |
| Eclipse debugger cannot hit breakpoint | Verify actual launched Java/source, stop duplicate process, correct line and request. Resume/stop promptly to release locks. Show source and actual packaged behavior separately if unresolved; do not fabricate hit. |
| Postman fails | Verify baseUrl and correct collection/environment/actual captured IDs, fresh session and dates; C first-org auto-selection check; no credential export; use disposable test schema for ordered suites. |
| Recording missing/incorrect | Stop, record actual error privately, correct fixture safely and re-record real activity. No AI-generated footage/voice presented as student discussion. No submission by assistant. |
Limitations: A local prototype no auth/tenant/ledger and no browser image upload; C distinct authorization/ledger/receipt, independent93/privacy13/native/off-host/rights gates pending. Verified ephemeral source projection and bounded extracted runtime smoke only; no retained final artifact or grade promise; exact combined CI evidence is bounded to intended fixture. Student must check Canvas and actual rubric/solo peer review. Authorship acknowledgment instructions: list actual AI/tools and outside materials and their roles truthfully, verify student's own contribution and understanding, follow instructor's required form, sign only accurate certificate; no prewritten false self-certification. Required legal notices/provenance preserved, no removing attribution to conceal assistance.

---

## 16. Academic requirements and evidence map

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
All applicable course mechanisms retained; optional seed/PostConstruct not claimed mandatory or invented. Lecture sample GET/PUT typo vs assignment GET/POST resolved in Report184; no false Spring MVC controller claim. Printed Dec5 2026 not Canvas verified, CLO9/10 assessment label discrepancy retained; rubric not grade promise.

## 17. Extended C exact endpoint index

All 93 registered method/path pairs, not a claim that every endpoint was executed. Use section 12 for role, request, response and precondition contracts. Compatibility routes use selected numeric IDs; modern paths may use public UUIDs. Do not exercise sensitive governance/identity mutations during an ordinary course demo.

| Method | Path | Resource method |
|---|---|---|
| POST | `/api/allocations` | `AllocationResource.create` |
| GET | `/api/allocations` | `AllocationResource.list` |
| POST | `/api/allocations/{id}/approve` | `AllocationResource.approve` |
| POST | `/api/allocations/{id}/issue` | `AllocationResource.issue` |
| POST | `/api/allocations/{id}/return` | `AllocationResource.returnAllocation` |
| POST | `/api/allocations/{id}/consume` | `AllocationResource.consume` |
| POST | `/api/allocations/{id}/cancel` | `AllocationResource.cancel` |
| POST | `/api/allocations/{id}/delete` | `AllocationResource.delete` |
| POST | `/api/allocations/{id}/revoke-sms-consent` | `AllocationResource.revokeSmsConsent` |
| GET | `/api/v2/auth/csrf` | `C1AuthResource.csrf` |
| POST | `/api/v2/auth/login` | `C1AuthResource.login` |
| POST | `/api/v2/auth/recover` | `C1AuthResource.recover` |
| POST | `/api/v2/auth/logout` | `C1AuthResource.logout` |
| GET | `/api/v2/orgs/{orgId}/members` | `C1GovernanceResource.members` |
| POST | `/api/v2/orgs/{orgId}/invitations` | `C1GovernanceResource.invite` |
| POST | `/api/v2/orgs/{orgId}/invitations/{invitationId}/revoke` | `C1GovernanceResource.revokeInvitation` |
| POST | `/api/v2/orgs/{orgId}/members/{memberId}/role` | `C1GovernanceResource.changeRole` |
| POST | `/api/v2/orgs/{orgId}/members/{memberId}/suspend` | `C1GovernanceResource.suspend` |
| POST | `/api/v2/orgs/{orgId}/transfer-ownership` | `C1GovernanceResource.startTransfer` |
| POST | `/api/v2/orgs/{orgId}/accept-transfer` | `C1GovernanceResource.acceptTransfer` |
| POST | `/api/v2/orgs/{orgId}/transfers/{transferId}/revoke` | `C1GovernanceResource.revokeTransfer` |
| POST | `/api/v2/invitations/redeem` | `C1InvitationResource.redeem` |
| GET | `/api/v2/session` | `C1SessionResource.session` |
| GET | `/api/v2/orgs` | `C1SessionResource.organizations` |
| POST | `/api/v2/session/active-org` | `C1SessionResource.activeOrganization` |
| GET | `/api/v2/account` | `C1SessionResource.account` |
| POST | `/api/v2/account/password` | `C1SessionResource.changePassword` |
| POST | `/api/v2/account/recovery-codes/rotate` | `C1SessionResource.rotateRecoveryCodes` |
| POST | `/api/v2/account/disable` | `C1SessionResource.disable` |
| GET | `/api/v2/demo/metadata` | `DemoMetadataResource.get` |
| POST | `/api/departments` | `DepartmentResource.create` |
| POST | `/api/departments/{id}/update` | `DepartmentResource.update` |
| POST | `/api/departments/{id}/delete` | `DepartmentResource.delete` |
| GET | `/api/departments` | `DepartmentResource.list` |
| GET | `/api/v2/orgs/{organizationId}/projects/{projectId}` | `InventoryResource.projectAccess` |
| POST | `/api/v2/orgs/{organizationId}/projects/{projectId}/lead-assignment` | `InventoryResource.assignLead` |
| GET | `/api/v2/orgs/{organizationId}/borrowers` | `InventoryResource.borrowerOptions` |
| GET | `/api/v2/orgs/{organizationId}/projects/{projectId}/allocations` | `InventoryResource.projectAllocations` |
| GET | `/api/v2/orgs/{organizationId}/projects/{projectId}/lead-options` | `InventoryResource.leadOptions` |
| POST | `/api/v2/orgs/{organizationId}/allocations` | `InventoryResource.createLinkedAllocation` |
| GET | `/api/v2/orgs/{organizationId}/borrowed-allocations` | `InventoryResource.borrowedList` |
| GET | `/api/v2/orgs/{organizationId}/borrowed-allocations/{allocationId}` | `InventoryResource.borrowedDetail` |
| POST | `/api/v2/orgs/{organizationId}/borrowed-allocations/{allocationId}/revoke-sms-consent` | `InventoryResource.revokeBorrowerConsent` |
| POST | `/api/v2/orgs/{organizationId}/allocations/{allocationId}/delete` | `InventoryResource.deleteProjectAllocation` |
| POST | `/api/v2/orgs/{organizationId}/resources/{resourceId}/receive` | `InventoryResource.receive` |
| POST | `/api/v2/orgs/{organizationId}/resources/{resourceId}/adjust` | `InventoryResource.adjust` |
| GET | `/api/v2/orgs/{organizationId}/resources/{resourceId}/movements` | `InventoryResource.movements` |
| GET | `/api/v2/orgs/{organizationId}/operations/{operationId}` | `InventoryResource.operationReceipt` |
| POST | `/api/v2/orgs/{organizationId}/allocations/{allocationId}/approve` | `InventoryResource.approve` |
| POST | `/api/v2/orgs/{organizationId}/allocations/{allocationId}/issue` | `InventoryResource.issue` |
| POST | `/api/v2/orgs/{organizationId}/allocations/{allocationId}/return` | `InventoryResource.returnAllocation` |
| POST | `/api/v2/orgs/{organizationId}/allocations/{allocationId}/consume` | `InventoryResource.consume` |
| POST | `/api/v2/orgs/{organizationId}/allocations/{allocationId}/cancel` | `InventoryResource.cancel` |
| GET | `/api/v2/orgs/{organizationId}/resources/{resourceId}` | `InventoryResource.resourceState` |
| POST | `/api/v2/orgs/{organizationId}/resources/{resourceId}/image/delete` | `InventoryResource.removeResourceImage` |
| GET | `/api/v2/orgs/{organizationId}/resources` | `InventoryResource.resourcePage` |
| GET | `/api/v2/orgs/{organizationId}/allocations/{allocationId}` | `InventoryResource.allocationState` |
| GET | `/api/v2/orgs/{organizationId}/allocations` | `InventoryResource.allocationPage` |
| POST | `/api/projects` | `ProjectResource.create` |
| POST | `/api/projects/{id}/update` | `ProjectResource.update` |
| POST | `/api/projects/{id}/delete` | `ProjectResource.delete` |
| GET | `/api/projects` | `ProjectResource.list` |
| GET | `/api/v2/orgs/{organizationId}/projects` | `ProjectWorkResource.projects` |
| POST | `/api/v2/orgs/{organizationId}/projects/{projectId}/update` | `ProjectWorkResource.updateProject` |
| POST | `/api/v2/orgs/{organizationId}/projects/{projectId}/delete` | `ProjectWorkResource.deleteProject` |
| GET | `/api/v2/orgs/{organizationId}/requirements` | `ProjectWorkResource.requirements` |
| GET | `/api/v2/orgs/{organizationId}/requirements/{requirementId}` | `ProjectWorkResource.requirement` |
| POST | `/api/v2/orgs/{organizationId}/requirements` | `ProjectWorkResource.createRequirement` |
| POST | `/api/v2/orgs/{organizationId}/requirements/{requirementId}/update` | `ProjectWorkResource.updateRequirement` |
| POST | `/api/v2/orgs/{organizationId}/requirements/{requirementId}/delete` | `ProjectWorkResource.deleteRequirement` |
| GET | `/api/v2/orgs/{organizationId}/audit` | `ReportingResource.audit` |
| GET | `/api/v2/orgs/{organizationId}/activity` | `ReportingResource.activity` |
| POST | `/api/v2/orgs/{organizationId}/exports` | `ReportingResource.export` |
| POST | `/api/requirements` | `ResourceRequirementResource.create` |
| POST | `/api/requirements/{id}/update` | `ResourceRequirementResource.update` |
| POST | `/api/requirements/{id}/delete` | `ResourceRequirementResource.delete` |
| GET | `/api/requirements` | `ResourceRequirementResource.list` |
| POST | `/api/resources` | `ResourceResource.create` |
| POST | `/api/resources/{id}/update` | `ResourceResource.update` |
| POST | `/api/resources/{id}/delete` | `ResourceResource.delete` |
| GET | `/api/resources` | `ResourceResource.list` |
| GET | `/api/resources/{id}/availability` | `ResourceResource.availability` |
| POST | `/api/resources/{id}/image` | `ResourceResource.uploadImage` |
| GET | `/api/resources/{id}/image` | `ResourceResource.getImage` |
| GET | `/api/v2/csrf` | `V2DepartmentResource.csrf` |
| GET | `/api/v2/departments/{id}` | `V2DepartmentResource.getDepartment` |
| POST | `/api/v2/departments` | `V2DepartmentResource.createDepartment` |
| GET | `/api/v2/workspace/overview` | `WorkspacePageResource.overview` |
| GET | `/api/v2/workspace/departments` | `WorkspacePageResource.departments` |
| GET | `/api/v2/workspace/projects` | `WorkspacePageResource.projects` |
| GET | `/api/v2/workspace/resources` | `WorkspacePageResource.resources` |
| GET | `/api/v2/workspace/requirements` | `WorkspacePageResource.requirements` |
| GET | `/api/v2/workspace/allocations` | `WorkspacePageResource.allocations` |

## 18. Source and evidence notes

Course Final A: `7f8c0746da18fd54b47f430ac1435ac36e605d67`. Extended C candidate: `677e98f01e6d067350c1198790210925b2bb1e6f` (draft PR61). Combined [Verify run 46176848139](https://github.com/newonathe/OrgResource/actions/runs/46176848139) completed successfully; prior detailed receipts distinguish Java 8 and Java 21, actual fixtures and tests. The course assignment and syllabus govern required work, with current Canvas instructions requiring student confirmation. The printed final deadline is December 5, 2026. Actual source projection and extracted A/C runtime smoke: [CI 46189852594](https://github.com/newonathe/OrgResource/actions/runs/46189852594) and [CI 46190773330](https://github.com/newonathe/OrgResource/actions/runs/46190773330). Both builds and bounded loopback HTTP/MySQL checks passed; generated files were removed. Final render, native rehearsal, distribution rights and instructor/student acceptance remain pending. Do not submit this manuscript as a finalized package.

## 19. Package path inventory and status

All paths below are relative to the named edition directory within `01 - OrgResource Software`. The source archive contained only the 291 exact manifest entries. Directory entries below mean their included file descendants, not the whole canonical directory tree. Generated files exist only after building; internal repository evidence is not part of the professor software folder.

| Edition | Included path | Included files |
|---|---|---:|
| A | `backend/.project` | 1 |
| A | `backend/.classpath` | 1 |
| A | `backend/.settings` | 3 |
| A | `backend/pom.xml` | 1 |
| A | `backend/mvnw` | 1 |
| A | `backend/mvnw.cmd` | 1 |
| A | `backend/.mvn/wrapper/maven-wrapper.properties` | 1 |
| A | `backend/src/main/java/app/entities` | 9 |
| A | `backend/src/main/java/app/repositories` | 5 |
| A | `backend/src/main/java/app/rest/controllers` | 5 |
| A | `backend/src/main/java/app/components` | 13 |
| A | `backend/src/main/java/app/reminders` | 11 |
| A | `backend/src/main/resources` | 2 |
| A | `backend/src/test/java/app/reminders/FakeTwilioTransportTest.java` | 1 |
| A | `backend/src/test/java/app/reminders/TwilioRestTransportTest.java` | 1 |
| A | `frontend/package.json` | 1 |
| A | `frontend/package-lock.json` | 1 |
| A | `frontend/vite.config.ts` | 1 |
| A | `frontend/src/pages` | 8 |
| A | `postman/OrgResource-Course-A-28-Routes.postman_collection.json` | 1 |
| A | `postman/OrgResource-Course-A-Local.postman_environment.json` | 1 |
| A | `postman/OrgResource-Course-A-Image-HTTP.postman_collection.json` | 1 |
| A | `postman/fixtures/academic-demo-image.png` | 1 |
| A | `scripts/course-a-demo.sql` | 1 |
| A | `scripts/start-portable-demo.ps1` | 1 |
| A | `scripts/run-api-acceptance.ps1` | 1 |
| C | `backend/mvnw` | 1 |
| C | `backend/mvnw.cmd` | 1 |
| C | `backend/.mvn/wrapper/maven-wrapper.properties` | 1 |
| C | `extended/backend/pom.xml` | 1 |
| C | `extended/backend/src/main/java/edu/orgresource/extended/C1Application.java` | 1 |
| C | `extended/backend/src/main/resources/application.properties` | 1 |
| C | `extended/backend/src/main/resources/application-c1-test.properties` | 1 |
| C | `extended/backend/src/main/resources/db/migration` | 7 |
| C | `extended/frontend/package.json` | 1 |
| C | `extended/frontend/package-lock.json` | 1 |
| C | `extended/frontend/vite.config.ts` | 1 |
| C | `extended/frontend/src/pages` | 10 |
| C | `postman/OrgResource-Extended-C3-28-Operations.postman_collection.json` | 1 |
| C | `postman/OrgResource-Extended-C3-Local.postman_environment.json` | 1 |
| C | `postman/OrgResource-Extended-C6a-Reporting.postman_collection.json` | 1 |
| C | `postman/fixtures/academic-demo-image.png` | 1 |

Generated after build: A `frontend/dist`, `backend/target/orgresource-0.1.0-SNAPSHOT.jar`; C `extended/frontend/dist`, `extended/backend/target/extended-backend-0.1.0-SNAPSHOT.jar`. Root convenience JARs, separate simulator application, legal/notice additions and rendered documents remain unretained/unapproved. Source-only references to README files, historical docs, and engineering verification scripts above are repository provenance, not instructions to open a missing file in the package. The instructor-facing path map does not require them.
