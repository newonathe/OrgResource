# OrgResource Project Guide
Student Organization Resource Planning and Allocation System · Enterprise Systems Programming

Source-bound manuscript for the sole final software. Final delivery requires the actual exported project, local verification, student review and rendered PDF. Examples below are proposed fictional exercises; expected outcomes are not observations. Source revision d3b5aa746ef6052d63e075a52b80559ccff5386f.

## 1. What the software does
OrgResource helps student organizations manage the departments responsible for activities, projects with time windows, reusable equipment and consumable supplies, resource requirements, and allocation requests. Authorized staff can inspect demand and shortages, reserve stock through approval, issue and return reusable items, and record consumables used. The authenticated workspace adds member requests, departmental stewardship, catalog images, CSV import, partial settlements, advisory reservation forecasts, audit/activity reports and a resource link/QR feature. All work is organized within a selected organization.

## 2. Software and Eclipse project
The delivery is one software system, Java 21 with Spring Boot 4.1.2, Jersey, Spring Data JPA/Hibernate, MySQL 8.0, Javax Validation through Apache BVal, Retrofit/Gson, and a React/TypeScript frontend. The Java source uses Jakarta REST and persistence annotations; Javax Validation is a separate explicit validator. There is no second edition to install. The local outer folder contains OrgResource Software/, OrgResource Project Guide.pdf and OrgResource Demonstration Script.docx (recording aid). The final Eclipse-exported archive for transfer is derived from the verified Software folder, outside it. Exact final membership is subject to final export inspection.

Within Software, backend/, frontend/ and postman/ must remain siblings; include functional setup/assets and required notices actually present. In source checkout these are extended/backend, extended/frontend and root postman. In Eclipse import the existing backend Maven/JDT project and the associated frontend/Postman projects from the exported archive into a fresh workspace. Set JavaSE-21, verify Maven dependencies and source/resources/test paths, resolve compiler errors before launch. Do not import a machine-specific workspace .metadata or previous Java8 project. Eclipse 2025-09 export/reimport was reported in Report217; latest exact export and debugger have not been independently inspected in this chat.

Build from the extracted Software directory in PowerShell with JDK21, Maven and Node >=20.19 (frontend/package.json specifies the minimum; use actual compatible Node version verified by build):
```powershell
java -version
mvn -version
node --version
npm --version
Push-Location frontend
npm ci
npm run build
Pop-Location
Push-Location backend
mvn clean package
Pop-Location
```
Use the actual Maven build tool/wrapper available in the delivered project. Do not skip tests to conceal failure. Maven copies sibling frontend/dist into static resources; expected backend/target/extended-backend-0.1.0-SNAPSHOT.jar. Inspect JAR membership for packaged HTML/assets and migration files, and record hash of the exact built artifact privately. The frontend dev server is not required for the packaged application.

## 3. Database connection, initialization and startup
Use only an independently owned disposable fictional MySQL 8.0 server bound to 127.0.0.1. Verify process PID, port, datadir, server UUID, MySQL version and that the new schema is empty. Never point the following sequence at existing user, shared or hosted data. Use a new schema named orgresource_cpx_ followed by exactly 12 lowercase hex characters. Use a separate DDL user for setup and restricted runtime account. Do not run arbitrary root SQL on an unverified server. No real credentials or codes in documentation, logs, exported Postman environment or video. 
Read-only checks in the verified connection:
```sql
SELECT DATABASE(), @@server_uuid, VERSION(), @@port, @@datadir;
SHOW TABLES;
```
The native fixture creates the empty schema and scoped accounts, explicitly bootstraps V7, grants table privileges, and then upgrades candidate schema offline. Source: scripts/verify-cpx-candidate-windows.py lines169–224. Reproduce the same guards using the locally approved setup; do not run the fixture against persistent demo data. Fixture cleanup stops its owned services, so the fixture itself is not the persistent interactive professor demo.

### 3.1 Required process settings (names, not secrets)
| Setting | Meaning |
|---|---|
| EXT_DB_URL | jdbc:mysql://127.0.0.1:PORT/owned_schema (actual verified port/name) |
| EXT_DB_USER / EXT_DB_PASSWORD | Runtime account; bootstrap temporarily uses scoped DDL account |
| EXT_DB_MIGRATION_URL / EXT_DB_MIGRATION_USER / EXT_DB_MIGRATION_PASSWORD | Separate migration connection (URL defaults to EXT_DB_URL) |
| EXT_SERVER_PORT | Default 8085; use known free loopback port |
| EXT_BOOTSTRAP_SLUG / EXT_BOOTSTRAP_ORG_NAME / EXT_BOOTSTRAP_USERNAME / EXT_BOOTSTRAP_DISPLAY_NAME / EXT_BOOTSTRAP_PASSWORD | One-time fictional owner/workspace inputs; protect password and generated recovery codes |
| EXT_SMS_ENABLED / EXT_REMINDER_MODE | false / DISABLED for ordinary demo |
| SPRING_PROFILES_ACTIVE | c1-test for explicitly isolated local HTTP; c1-test,cpx-candidate only after candidate schema prepared |
| EXT_CONTACT_ENCRYPTION_KEY / EXT_CONTACT_ENCRYPTION_KEY_ID | Private fixture key configuration only if exercising consent/reminder; never show keys |

Set protected process environment outside recording, not a checked-in .env or command history with secrets. For V7 offline bootstrap set c1-test and the scoped DDL credentials; run:
```powershell
java -jar backend/target/extended-backend-0.1.0-SNAPSHOT.jar --bootstrap
```
This invokes C1Application.offlineBootstrap and C1BootstrapService, not a fabricated @PostConstruct initializer. Normal Flyway baseline applies V1–V7 and Hibernate validates. Capture schema and counts without showing the recovery codes printed once. The bootstrap refuses an existing organization/account; do not repeat it to restart the app. Restore EXT_DB_USER/PASSWORD to runtime credentials. Give exact required per-table privileges: stock_movement and audit_event SELECT,INSERT only; flyway_schema_history SELECT; session and other applicable mutable tables scoped per fixture. DDL permission stays with migration user.

### 3.2 Prepare the complete candidate schema
Stop owned application before offline migration. Set CPX_MIGRATION_URL to exact loopback JDBC URL matching the schema pattern, CPX_MIGRATION_USER/PASSWORD to scoped DDL credentials, CPX_MIGRATION_SERVER_UUID to actual checked UUID and CPX_MIGRATION_CONFIRM to MIGRATE FICTIONAL followed by a space and exact schema name. The command refuses wrong UUID, non-MySQL8.0, incorrect URL/name/confirmation and absent V7.
```powershell
java -jar backend/target/extended-backend-0.1.0-SNAPSHOT.jar --migrate-cpx-candidate
```
Verify exact V1–V11 history and 20 expected base tables including Flyway history:
```sql
SELECT installed_rank,version,script,checksum,success FROM flyway_schema_history ORDER BY installed_rank;
SELECT TABLE_NAME,ENGINE FROM information_schema.TABLES
WHERE TABLE_SCHEMA=DATABASE() AND TABLE_TYPE='BASE TABLE' ORDER BY TABLE_NAME;
```
Grant runtime SELECT,INSERT,DELETE on project_request_member and SELECT,INSERT on cpx_resource_import (exact scoped fixture grants). Candidate startup validates both migration locations; it does not automatically upgrade. No checksum editing or Flyway repair. This procedure is for isolated fictional loopback only; not a production migration instruction.

### 3.3 Start and connect
Set c1-test,cpx-candidate in the isolated process and use runtime account and ordinary disabled reminders. Launch same JAR without offline argument. Open http://127.0.0.1:8085/ (or actual configured port) and use the fictional owner's login. GET /api/v2/demo/metadata reports catalogEnabled=true for candidate. Use the selected organization; match Postman origin exactly. Default non-test session cookie is Secure/HttpOnly/SameSite=Lax with 30m inactivity, so do not change hosted security to make HTTP work. Test profile permits the controlled local HTTP cookie. Stop only the owned Java process; restarting same prepared schema must retain existing data. Candidate encrypted backup/restore qualification remains outstanding, so do not claim V11 recovery or production deployment.

## 4. Program structure and source navigation
In backend/src/main/java/edu/orgresource/extended:
| Package | Purpose |
|---|---|
| rest | Jersey resources, URL paths and request handling |
| api | JSON DTOs, Javax request validation and mapped errors |
| service | C1Component forwarding; C1Service, InventoryService and feature-specific components/services |
| domain | Five original business entities and enums |
| repository | Spring Data interfaces, JPQL, derived queries, scoped locks and native inventory SQL |
| identity / security | Authenticated workspace, membership, credentials, session/CSRF, tenant boundaries |
| integration / scheduler | Retrofit/Gson local provider transport and bounded scheduled lifecycle |
| config / ops | Jersey registration, migration validation and optional probes |

A request reaches Jersey, which maps method/path and JSON to DTO. ResourceResource uses @Autowired C1Component and C1RequestValidator. C1Component calls C1Service; inventory operations forward to InventoryService. The service validates tenant, role and domain rules, uses repository/JDBC and transaction boundaries, and returns a view serialized as JSON. The browser and Postman share the same API. Do not confuse controller forwarding with generic unrestricted CRUD. Source breakpoint example: rest/ResourceResource.java lines30–32 -> service/C1Component.java line44 -> service/C1Service.java lines187–188 -> service/InventoryService.java lines104–131. Actual breakpoint hit pending final export proof.

## 5. Data model and business rules
Department one-to-many Project; Project one-to-many ResourceRequirement; Resource one-to-many ResourceRequirement; ResourceRequirement one-to-many Allocation. The four Java ManyToOne associations use scoped composite joins. Organization identity is a common tenant boundary. The five original classes plus eight identity/governance JPA classes are mapped; expected physical schema has 20 tables. Stock history and transient receipts are JDBC-managed, session tables framework-managed, project entitlement/import receipt JDBC-managed, and Flyway history migration-managed. Report221 contains complete source-derived field/type/nullability crosswalk, 116 repository method declarations and all migration locators; include its actual field/repository sections as appendices in final PDF (do not ask professor to open internal handoff records).

Use DepartmentRepository.findByOrganizationIdOrderById for derived query example; AllocationRepository.countHistoricallyApprovedByProject for JPQL history guard; AllocationRepository.findInventoryListBalances for native SQL ledger/hold/custody aggregate. Distinguish Java property JPQL from physical-column SQL. Javax DTO validator checks @NotBlank, @Size, @NotNull, @Positive, @Min and @Max; service checks dependencies, time, membership and stock. Uniqueness and referential integrity enforced in MySQL. 
Project create uses future Manila time, end later than start; issue/consume allowed during project window. Active approved holds exclude ended projects, outstanding reusable custody remains until actually settled, including overdue items. Available reusable = total - active approved holds - outstanding issued custody; consumable = remaining total - active approved holds. Ledger sums must match stored total/issued quantities; negative availability refused. PENDING does not reserve; APPROVED reserves; ISSUED holds physical custody; RETURNED returns reusable; CONSUMED reduces consumable total; CANCELLED releases eligible hold. SETTLED_WITH_LOSS records terminal loss. Partial return decreases issued custody without reducing total; damaged/lost write-off decreases both total and custody. Requirement coverage is different from stock availability and counts completed fulfillment. Forecast is advisory, not a future reservation guarantee.

## 6. Postman evaluation
Import the four collection files under postman/ and local environment OrgResource-Extended-C3-Local.postman_environment.json. Use local origin only. P1 and P2 use baseUrl, username, password, imagePath; newer suites use generated postman* variables and explicit loopback port. Read collection setup scripts before running. Set actual image fixture path; CSV fixture relative to collection runner working directory as specified in request. Never reuse old run IDs, dates, cookies or credentials. Ordered suites create and mutate fictional records; run only in fresh disposable target. The complete reference in Appendix A gives exact named cases; use selected cases manually for professor's evaluation.
GET /api/v2/auth/csrf, save token privately; POST /api/v2/auth/login with fictional account, Origin and X-CSRF-TOKEN; use returned fresh token; GET /api/v2/orgs, confirm exact UUID; POST /api/v2/session/active-org with organizationId; refresh CSRF; check session. Some collections automatically choose an eligible/first workspace; ensure it is the intended isolated one. Never bypass origin or authorization. 
Legacy /api uses numeric IDs and direct JSON; most /api/v2/orgs paths use UUIDs and modern JSON envelope {data,requestId}. GET retrieves, POST submits, including delete operations. Modern versioned mutations require actual If-Match quoted "vN" where declared and operationId + Idempotency-Key where declared; keep original key/body/precondition for the same uncertain operation. New operation gets fresh UUID and at least 128-bit random key. Read receipt/movement before retry; a missing temporary receipt does not prove no commit. CSV import own durable GET receipt remains recovery path after rename; stock immediate replay ETag/key behavior has directed residual test pending. 
Expected common errors: 400 input/format, 401 unauthenticated, 403 denied role or Origin/CSRF, 404 absent/hidden scope, 409 conflict/state/dependency/frozen/no selected org, 412 stale version, 428 missing precondition on applicable versioned endpoints. Actual response codes vary per route, inspect named tests; never assume every error applies to every route. GET does not intentionally mutate business state; session refresh/cleanup may separately affect session rows.

## 7. Core REST operations and component steps
The following 28 core operations preserve the proposal's 25 signatures and add image upload/read and consent revocation. Inputs use actual IDs returned by the application. Standard legacy successful creates 201, reads and other successful actions 200. Views: Department{id,name}; Project{id,departmentId,name,startAt,endAt}; Resource{id,publicId,name,type,totalQuantity,availableQuantity}; Requirement{id,projectId,resourceId,quantity,allocatedQuantity,shortageQuantity}; Allocation includes publicId, requirementId, quantity, borrowerName, status, consent/reminder metadata, timestamps. Contact is redacted. Actual response includes other fields where defined by ApiDtos.java; use returned JSON, not an invented literal snapshot. Delete returns message. All core controller methods delegate via C1Component; service names below are actual C1Service methods or inventory implementation. 
| Method/path under /api | Input | Method steps / output / SQL effect | Main refusal |
|---|---|---|---|
| POST /departments | name | createDepartment: require manager, normalize name, save -> DepartmentView, INSERT department | invalid/duplicate |
| GET /departments | none | listDepartments: scoped finder -> list; SELECT department | scope |
| POST /departments/{id}/update | name | updateDepartment: lock scoped row, exclude own ID in duplicate check, save -> view, UPDATE name/key | duplicate/missing |
| POST /departments/{id}/delete | none | deleteDepartment: lock, check project dependency, delete/flush -> message, DELETE unused row | projects or V8 affiliation FK |
| POST /projects | departmentId,name,startAt,endAt | createProject: scoped department, parse dates/future check, save -> view, INSERT project | bad period/foreign dept |
| GET /projects | optional departmentId | listProjects: rich read, validate filter -> list, SELECT project | invalid/missing filter |
| POST /projects/{id}/update | name,startAt,endAt | updateProject: lock, saveProjectFields checks dates and historical approval -> view, UPDATE | dates locked/invalid |
| POST /projects/{id}/delete | none | deleteProject/removeProject: dependency check then delete -> message, DELETE unused project | requirements/entitlement FK |
| POST /resources | name,type,totalQuantity | createResource -> initializeResource: stock role, normalize, save, INITIAL movement if positive -> view, INSERT resource/movement | duplicate/invalid |
| GET /resources | optional type | listResources: scoped read, ledger-aware balance -> list, SELECT | scope/invalid enum |
| POST /resources/{id}/update | name,totalQuantity,expectedTotalQuantity | updateResource -> updateLegacyResource: lock, expected stock, commitments, save and ADJUST if changed -> view, UPDATE/INSERT movement | stale/below commitments |
| POST /resources/{id}/delete | none | deleteResource -> deleteLegacyResource: active, zero, no image/requirements/history, delete -> message | history/dependency/nonzero |
| GET /resources/{id}/availability | none | resourceAvailability: scoped ledger balance -> resourceId/availableQuantity, SELECT | missing/scope/integrity |
| POST /resources/{id}/image | multipart file PNG/JPEG | storeResourceImage: validate bounded bytes/type, persist image -> image metadata, UPDATE resource BLOB/type | invalid/image size |
| GET /resources/{id}/image | none | resourceImage: scoped image retrieval -> raw bytes/content type, SELECT | missing/scope |
| POST /requirements | projectId,resourceId,quantity | createRequirement/saveNewRequirement: scoped parents, active resource, save -> view, INSERT requirement | duplicate/invalid/archive; legacy ended-project parity open |
| GET /requirements | optional projectId | listRequirements: rich read, filter, calculate coverage -> list, SELECT | missing/invalid filter |
| POST /requirements/{id}/update | quantity | updateRequirement: lock project/resource/requirement, unended and coverage/pending bounds, save -> view, UPDATE | ended/below commitments |
| POST /requirements/{id}/delete | none | deleteRequirement/removeRequirement: lock and check allocation history, delete -> message | dependency |
| POST /allocations | requirementId,quantity,borrowerName,optional phoneNumber,smsConsent | createAllocation: scope, active resource, unended project, quantity, consent, save PENDING -> view, INSERT allocation | invalid/ended |
| GET /allocations | optional requirementId,status | listAllocations: scoped filtered repository -> list, SELECT | invalid/scope |
| POST /allocations/{id}/approve | none | approveAllocation -> legacyTransition: pending, stock and shortage checks -> APPROVED, UPDATE allocation, hold changes | insufficient stock/coverage |
| POST /allocations/{id}/issue | none | issueAllocation -> legacyTransition: approved reusable, active project -> ISSUED, UPDATE + ISSUE movement | invalid state/type/time |
| POST /allocations/{id}/return | none | returnAllocation -> legacyTransition: issued reusable whole return -> RETURNED, UPDATE + RETURN movement | partial already settled/invalid state |
| POST /allocations/{id}/consume | none | consumeAllocation -> legacyTransition: approved consumable, active period -> CONSUMED, UPDATE total/status + CONSUME | invalid state/type/time |
| POST /allocations/{id}/cancel | none | cancelAllocation -> legacyTransition: pending/approved -> CANCELLED, UPDATE releases hold | invalid state |
| POST /allocations/{id}/delete | none | deleteAllocation -> deleteLegacyAllocation: never approved PENDING/CANCELLED only, DELETE | protected history |
| POST /allocations/{id}/revoke-sms-consent | none | revokeSmsConsent -> revokeLegacySmsConsent: remove contact envelope and consent under scope, UPDATE allocation | missing/scope |
Source ranges: rest/{DepartmentResource,ProjectResource,ResourceResource,ResourceRequirementResource,AllocationResource}.java, service/C1Component.java36–66, C1Service.java68–451 and InventoryService.java104–361; field/query source references in Report221. Do not imply every mutation writes audit_event: demonstrate actual rows, distinguish stock ledger from audit.

## 8. Practical fictional demonstration
For an isolated throwaway chain create department, future project, zero-stock resource, requirement, pending allocation. Read all five. Update department/project/requirement/name as eligible; restore quantities before requests. Delete allocation, requirement, resource, project, department in reverse dependency order. Zero-stock resource must have no INITIAL movement, no image and no prior stock history. Verify absence via scoped lists and SQL. This is a proposed course CRUD exercise, not evidence already executed.

For the main workshop create a separate reusable pool of 10 units, requirement(s) and a future project with a start close enough to demonstrate actual active time without altering the system clock. Example: holds2 and issued5 -> available3; return2 usable -> available5, custody3; write off1 damaged -> total9, custody2, available5; return2 -> total9, custody0, available7. All numbers assume exactly those commitments, no other changes. Demonstrate approved holds, issue and partial settlements with actual responses and movement rows; for consumable use a separate pool, approve then consume, show total decrease and zero issued custody. For cancellation demonstrate pending or approved eligible case; retain historically approved records. Use actual IDs and current version, not sample IDs or dates.

## 9. Candidate extensions
All paths in this section are under /api/v2/orgs/{organizationId}. Select same organization before demonstration; use actual authorization role. Versioned operations include actual ETag and operation key where specified.
| Workflow | Inputs, method and result | Business DB effect |
|---|---|---|
| Catalog list/detail/image | GET /catalog with departmentId,search,type,includeArchived,limit,cursor; GET /catalog/{resourceId}, /image; CpxCatalogService | Scoped metadata/availability and image bytes, reads only |
| Department affiliation | GET /my-department or /members/{membershipId}/department; POST latter with operationId,departmentId (nullable to clear), key/version | UPDATE membership primary_department_id/version; scoped department check |
| Metadata | GET/POST /resources/{resourceId}/metadata; POST operationId,departmentId,unit,category,location,description, key/version | UPDATE resource stewardship and metadata |
| Archive/restore | POST /resources/{resourceId}/archive or /unarchive, operationId,key,version | UPDATE archived_at; rejects unresolved commitments; preserve history |
| Versioned image | POST /resources/{resourceId}/image multipart file, If-Match | UPDATE BLOB and version; GET catalog image for authorized member |
| Request eligibility | GET /requestable-projects; GET /requestable-requirements?projectId=UUID; limit,cursor | Read eligible project/requirement projections |
| Entitlement | GET /projects/{projectId}/request-membership?membershipId=UUID; POST same path operationId,membershipId,granted,key,version | INSERT/DELETE project_request_member, project version; affects future requests |
| Member request | POST /self-requests operationId,requirementId,quantity,key; GET /my-requests; POST /self-requests/{requestId}/cancel operationId,key,version | INSERT linked PENDING allocation with durable identity; own pending cancel; no immediate stock reserve |
| Inbox | GET /inbox | Read own relevant activity/requests and governance metadata; do not infer notification delivery |
| Settlement | GET/POST /allocations/{allocationId}/settlements; POST operationId,kind,quantity,key,version | Append partial movement, UPDATE custody status/total as applicable; 409 excess or invalid state |
| Forecast | GET /resources/{resourceId}/reservation-forecast?startAt=...&endAt=... | Bounded read-only 90-day advisory forecast, guaranteed=false |
| CSV import | POST /resource-imports/preview multipart file; POST /resource-imports multipart file,operationId,previewDigest,key; GET /resource-imports/{operationId} | Preview read only; commit atomically creates resources and initial movements plus durable receipt; invalid/changed digest refused |
| Reports | POST /reports/export {schemaVersion:1,dataset,format,limit,optional cursor/filter as actual request}; e.g. STOCK_RECONCILIATION,TENANT_JSON | Scoped read export, raw file and optional X-Next-Cursor; no stock mutation |
| Governance discovery | GET /invitations with limit,cursor,status; GET /transfers/pending | Metadata only, eligible roles/actors; no raw invitation token or ownership mutation |
Additional baseline governance, identity, stock, project and reporting operations are in Appendix A with exact Postman cases. For each use actual source/method rather than generic assumed behavior. CPX resource/controller sources inspected at d3b5aa746ef6052d63e075a52b80559ccff5386f: CpxCatalogResource c592225b, CpxRequestResource 29d8dd68, CpxForecastResource 647dcdc0, CpxSettlementResource 7661c796, CpxReportsResource 6efa4337, CpxResourceImportResource a3a2958e, C1GovernanceResource 3dcb4a11. Report218/219/221 describe directed residuals; no production readiness claim.

## 10. Scheduling, Retrofit and images
C1Application.WebScheduling enables scheduling only for servlet runtime. C1ReminderScheduler.scheduledReminderTick uses fixed delay default60000ms; samples Manila/business clocks, expires eligible commitments, recovers stale claims and prunes completed expired transient receipts. If reminder enabled in controlled fixture, selects due ISSUED reusable consented allocations within 24h; C3ReminderService claims, prepares and authorizes, dispatcher sends after claim transactions, records result. C3ReminderTransport uses FAKE_TWILIO or TWILIO_VIRTUAL loopback-only Retrofit; TwilioMessagesApi POST form To,From,Body and Gson response. Default DISABLED; show actual local protocol only if fixture is available. Never show keys/phone or claim delivered SMS; instructor acceptance of loopback external-service substitute remains unconfirmed. 
Upload synthetic PNG/JPEG via file multipart; source ResourceResource handles bounded stream, service validates/stores MEDIUMBLOB plus MIME; GET returns raw bytes and no-store/nosniff. Demonstrate HTTP response, SQL OCTET_LENGTH and UI; do not expose raw BLOB. Image/QR links require scoped authenticated access. Actual QR decode remains outstanding despite reported packaged browser flow.

## 11. User interface
Open packaged loopback home; HashRouter navigation is /#/ followed by path. Login and selected workspace first. App.tsx c7817364: overview, departments, projects, resources, requirements, allocations, project-work, borrowed, reminders, account, governance, activity, exports, catalog, my-requests, inbox and resource/:organizationId/:resourceId when candidate active. Owner/admin/custodian see applicable rich views; member/lead restricted by role and assignment. Show actual controls available in session. Use catalog/detail link and member request from eligible project, not unauthorized rich data. The QR is a resource deep link, not a credential. Do not show an unverified hosted URL or live data.

## 12. Database inspection, debugger and restart
Use read-only SQL after confirming schema identity; substitute actual numeric IDs in private editor. Use organization predicate on every business query. Examples (replace 101/202/303 with actual fictional IDs, never hard-code them as evidence):
```sql
SELECT id,name FROM department WHERE organization_id=101 ORDER BY id;
SELECT id,department_id,name,start_at,end_at FROM project WHERE organization_id=101 ORDER BY id;
SELECT id,name,type,total_quantity,OCTET_LENGTH(image_bytes) AS image_size
FROM resource WHERE organization_id=101 AND id=202;
SELECT id,project_id,resource_id,quantity FROM resource_requirement WHERE organization_id=101;
SELECT id,requirement_id,resource_id,quantity,status FROM allocation WHERE organization_id=101;
SELECT kind,quantity,delta_total,delta_issued FROM stock_movement
WHERE organization_id=101 AND resource_id=202 ORDER BY id;
SELECT COALESCE(SUM(delta_total),0) AS ledger_total,COALESCE(SUM(delta_issued),0) AS ledger_issued
FROM stock_movement WHERE organization_id=101 AND resource_id=202;
SELECT created_count,format_version FROM cpx_resource_import WHERE org_id=101;
SELECT COUNT(*) FROM project_request_member WHERE org_id=101 AND project_id=303;
```
No SELECT * on credentials, sessions, recovery or contact columns. Debug actual exported project using source-level breakpoint at ResourceResource.create; stop packaged server to avoid conflict, run C1Application with same verified isolated schema/candidate settings in Eclipse, send one authorized request, step through validator/component/service/repository, resume promptly, inspect actual HTTP201 and row. Invalid DTO produces expected400 and unchanged row count. Stop only owned debug launch, restart same JAR/schema, verify same existing IDs and state. Native final debugger and extracted runtime remain pending; do not claim these expected results were observed.

## 13. Troubleshooting and evaluation limits
| Symptom | Safe action |
|---|---|
| Build error | Verify Java21, Maven, Node and exact extracted sibling paths; inspect first actual error. |
| Missing UI | Build frontend before Maven; inspect static JAR assets. |
| Wrong schema/port | Stop before writes; verify owned process and actual URL, UUID, datadir. |
| Flyway validation/refusal | Confirm V7 bootstrap and offline candidate command; never edit checksums or use repair to pass. |
| Login/CSRF denied | Confirm same numeric origin, cookie and current token, intended workspace/role. |
| Project not active | Check Manila project start/end and actual clock, wait until valid window. |
| 409 conflict | Inspect actual body and current state/dependency/stock; avoid destructive workaround. |
| 412/428 | Fetch actual current ETag and reconcile prior uncertain request before retry. |
| Uncertain import/stock | Preserve operation identity; read actor-scoped durable receipt/movement, no blind new key. |
| Image/QR problem | Use actual synthetic file and authorized view; real QR decode pending. |
| Reminder missing | Disabled by design; controlled loopback proof only. |
| Recovery/deployment | Existing V7 backup tools refuse V11; no unsupported hosted upgrade or restore. |

## 14. Academic coverage and final verification
Demonstrate actual Eclipse project, dependencies, Jersey/Spring/Autowired, five entities and relationships, Javax validation, repositories and JPQL, MySQL initialization and rows, all REST definitions in Postman, scheduling and Retrofit/Gson controlled HTTP, image handling and integrated portal. Supporting protected tables are service/framework-owned; no unsafe generic CRUD. Source coverage is not instructor acceptance of every internal entity or loopback Twilio substitute. Student must review and understand the work and accurately acknowledge outside assistance per course policy. Student records the actual discussion and submits actual Eclipse export, guide and video using Canvas. No claim of production readiness, external SMS delivery or guaranteed grade. Final exact package, local rendered PDF/DOCX and student rehearsal remain open.

## Appendix A — 121 route request reference
P1–P4 are the four collection files in the following order. Each line names one representative request case (prefer explicit 2xx case), exact source method, request query/body and direct headers, and literal status assertions found across matching cases. Expected codes are test definitions, not new observed results. A dash in negative column means no explicit literal captured by this extraction, not absence of error cases. Other assertions and collection pre-request scripts remain authoritative for dynamic bodies, generated IDs, cookies, CSRF and header setup. Body and query contain fixture variables, not ready-to-send literals. Read outputs in the actual named case and source DTO; response schemas and error details are still to be reconciled for all noncore routes before final PDF acceptance. This appendix retains all signatures without pretending exhaustive semantic review.
- P1: OrgResource-Extended-C3-28-Operations.postman_collection.json
- P2: OrgResource-Extended-C6a-Reporting.postman_collection.json
- P3: OrgResource-Extended-V7-Supplementary.postman_collection.json
- P4: OrgResource-Extended-CPX-Candidate.postman_collection.json

| # | Route | Java method | Representative Postman case | Query example | Body example | Direct version/key headers | Asserted success | Asserted refusal |
|---:|---|---|---|---|---|---|---|---|
| 1 | POST /api/allocations/{id}/approve | AllocationResource.approve | P1: A03 POST approve reusable Allocation | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 2 | POST /api/allocations/{id}/cancel | AllocationResource.cancel | P1: A07 POST cancel Allocation | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 3 | POST /api/allocations/{id}/consume | AllocationResource.consume | P1: A06 POST consume consumable Allocation | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 4 | POST /api/allocations/{id}/delete | AllocationResource.delete | P1: A08-REFUSED POST issued Allocation delete | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 5 | POST /api/allocations/{id}/issue | AllocationResource.issue | P1: A04 POST issue reusable Allocation | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 6 | POST /api/allocations/{id}/return | AllocationResource.returnAllocation | P1: A05 POST return reusable Allocation | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 7 | POST /api/allocations/{id}/revoke-sms-consent | AllocationResource.revokeSmsConsent | P1: A09 POST revoke SMS consent | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 8 | GET /api/allocations | AllocationResource.list | P1: A02 GET Allocations by status and requirement | `status=PENDING&requirementId={{mainRequirementId}}` | `—` | Collection scripts/common headers | See named test script | — |
| 9 | POST /api/allocations | AllocationResource.create | P1: A01 POST reusable Allocation | `—` | `{"requirementId":{{mainRequirementId}},"quantity":4,"borrowerName":"C3 Fictional Borrower {{runTag}}","phoneNumber":"+15555550123","smsConsent":true}` | Collection scripts/common headers | See named test script | — |
| 10 | POST /api/departments/{id}/delete | DepartmentResource.delete | P1: D04 POST eligible Department delete | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 11 | POST /api/departments/{id}/update | DepartmentResource.update | P1: D03 POST Department update | `—` | `{"name":"C3 {{runTag}} updated department"}` | Collection scripts/common headers | See named test script | — |
| 12 | GET /api/departments | DepartmentResource.list | P1: D02 GET Departments | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 13 | POST /api/departments | DepartmentResource.create | P1: PREP-01 POST workflow Department | `—` | `{"name":"C3 {{runTag}} workflow department"}` | Collection scripts/common headers | See named test script | — |
| 14 | POST /api/projects/{id}/delete | ProjectResource.delete | P1: P04 POST eligible Project delete | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 15 | POST /api/projects/{id}/update | ProjectResource.update | P1: P03 POST Project update | `—` | `{"name":"C3 {{runTag}} updated project","startAt":"{{projectStartUpdate}}","endAt":"{{projectEndUpdate}}"}` | Collection scripts/common headers | See named test script | — |
| 16 | GET /api/projects | ProjectResource.list | P1: P02 GET Projects | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 17 | POST /api/projects | ProjectResource.create | P3: 01 Session and local fixtures / 012 Set up a fictional loan project | `—` | `{"departmentId":{{postmanNumericDepartment}},"name":"Postman {{postmanRun}} loan project","startAt":"{{postmanStart}}","endAt":"{{postmanEnd}}"}` | Collection scripts/common headers | 201 | — |
| 18 | POST /api/requirements/{id}/delete | ResourceRequirementResource.delete | P1: Q04-REFUSED POST referenced Requirement delete | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 19 | POST /api/requirements/{id}/update | ResourceRequirementResource.update | P1: Q03 POST Requirement update | `—` | `{"quantity":9}` | Collection scripts/common headers | See named test script | — |
| 20 | GET /api/requirements | ResourceRequirementResource.list | P1: Q02 GET Requirements by project | `projectId={{workflowProjectId}}` | `—` | Collection scripts/common headers | See named test script | — |
| 21 | POST /api/requirements | ResourceRequirementResource.create | P1: PREP-04 POST consumable Requirement | `—` | `{"projectId":{{workflowProjectId}},"resourceId":{{consumableResourceId}},"quantity":10}` | Collection scripts/common headers | See named test script | — |
| 22 | GET /api/resources/{id}/availability | ResourceResource.availability | P1: R05 GET Resource availability | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 23 | POST /api/resources/{id}/delete | ResourceResource.delete | P1: R04-REFUSED POST nonempty Resource delete | `—` | `—` | Collection scripts/common headers | See named test script | — |
| 24 | GET /api/resources/{id}/image | ResourceResource.getImage | P1: IMAGE-02 GET PNG bytes | `—` | `—` | Collection scripts/common headers | See named test script | 404 |
| 25 | POST /api/resources/{id}/image | ResourceResource.uploadImage | P3: 03 Resource versioning, stock and images / 043 Seed a tracked fictional PNG | `—` | `file: file (postman/fixtures/academic-demo-image.png)` | Collection scripts/common headers | 200 | — |
| 26 | POST /api/resources/{id}/update | ResourceResource.update | P1: R03 POST Resource update | `—` | `{"name":"C3 {{runTag}} reusable updated","totalQuantity":12,"expectedTotalQuantity":10}` | Collection scripts/common headers | See named test script | — |
| 27 | GET /api/resources | ResourceResource.list | P1: R02 GET Resources by type | `type=REUSABLE` | `—` | Collection scripts/common headers | See named test script | — |
| 28 | POST /api/resources | ResourceResource.create | P3: 01 Session and local fixtures / 014 Set up a fictional reusable resource | `—` | `{"name":"Postman {{postmanRun}} reusable","type":"REUSABLE","totalQuantity":10}` | Collection scripts/common headers | 201 | — |
| 29 | POST /api/v2/account/disable | C1SessionResource.disable | P3: 06 Governance, recovery and account lifecycle / 098 Disable the generated invited account | `—` | `{{postmanIdentityRequest}}` | Collection scripts/common headers | 204 | — |
| 30 | POST /api/v2/account/password | C1SessionResource.changePassword | P3: 06 Governance, recovery and account lifecycle / 091 Change the fictional account password | `—` | `{{postmanIdentityRequest}}` | Collection scripts/common headers | 200 | — |
| 31 | POST /api/v2/account/recovery-codes/rotate | C1SessionResource.rotateRecoveryCodes | P3: 06 Governance, recovery and account lifecycle / 090 Rotate the fictional account's one-time recovery codes | `—` | `{{postmanIdentityRequest}}` | Collection scripts/common headers | 200 | — |
| 32 | GET /api/v2/account | C1SessionResource.account | P3: 01 Session and local fixtures / 008 Read account status | `—` | `—` | Collection scripts/common headers | 200 | 401 |
| 33 | GET /api/v2/auth/csrf | C1AuthResource.csrf | P2: AUTH-01 CSRF | `—` | `—` | Collection scripts/common headers | 200 | — |
| 34 | POST /api/v2/auth/login | C1AuthResource.login | P2: AUTH-02 sign in | `—` | `{"username":"{{username}}","password":"{{password}}"}` | Collection scripts/common headers | 200 | — |
| 35 | POST /api/v2/auth/logout | C1AuthResource.logout | P3: 02 Project ownership and version checks / 018 Sign out as Owner before invitation redemption | `—` | `—` | Collection scripts/common headers | 204 | — |
| 36 | POST /api/v2/auth/recover | C1AuthResource.recover | P3: 06 Governance, recovery and account lifecycle / 095 Recover the fictional sign-in with a rotated one-time code | `—` | `{{postmanIdentityRequest}}` | Collection scripts/common headers | 200 | — |
| 37 | GET /api/v2/csrf | V2DepartmentResource.csrf | P3: 01 Session and local fixtures / 009 Read the v2 department CSRF token | `—` | `—` | Collection scripts/common headers | 200 | — |
| 38 | GET /api/v2/demo/metadata | DemoMetadataResource.get | P3: 01 Session and local fixtures / 001 Inspect the workspace demo classification | `—` | `—` | Collection scripts/common headers | 200 | — |
| 39 | GET /api/v2/departments/{id} | V2DepartmentResource.getDepartment | P3: 01 Session and local fixtures / 011 Read the created department via v2 | `—` | `—` | Collection scripts/common headers | 200 | — |
| 40 | POST /api/v2/departments | V2DepartmentResource.createDepartment | P3: 01 Session and local fixtures / 010 Create a fictional department via v2 | `—` | `{"name":"Postman {{postmanRun}} department"}` | Collection scripts/common headers | 201 | — |
| 41 | POST /api/v2/invitations/redeem | C1InvitationResource.redeem | P3: 02 Project ownership and version checks / 020 Redeem Lead invitation | `—` | `{{postmanIdentityRequest}}` | Collection scripts/common headers | 201 | — |
| 42 | GET /api/v2/orgs/{organizationId}/activity | ReportingResource.activity | P2: C6A-02 bounded activity | `limit=25` | `—` | Collection scripts/common headers | 200 | 400 |
| 43 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/approve | InventoryResource.approve | P3: 04 Requirements and allocation lifecycle / 066 Approve the loan allocation | `—` | `{"operationId":"{{postmanOperationId}}"}` | If-Match: {{postmanAllocationLoanEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 44 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/cancel | InventoryResource.cancel | P3: 04 Requirements and allocation lifecycle / 071 Cancel the cancel allocation | `—` | `{"operationId":"{{postmanOperationId}}"}` | If-Match: {{postmanAllocationCancelEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 45 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/consume | InventoryResource.consume | P3: 04 Requirements and allocation lifecycle / 070 Consume the use allocation | `—` | `{"operationId":"{{postmanOperationId}}"}` | If-Match: {{postmanAllocationUseEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 46 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/delete | InventoryResource.deleteProjectAllocation | P3: 04 Requirements and allocation lifecycle / 072 Delete a canceled allocation that was never approved | `—` | `—` | If-Match: {{postmanAllocationCancelEtag}} | 200 | 409 |
| 47 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/issue | InventoryResource.issue | P3: 04 Requirements and allocation lifecycle / 067 Issue the loan allocation | `—` | `{"operationId":"{{postmanOperationId}}"}` | If-Match: {{postmanAllocationLoanEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 48 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/return | InventoryResource.returnAllocation | P3: 04 Requirements and allocation lifecycle / 068 Return the loan allocation | `—` | `{"operationId":"{{postmanOperationId}}"}` | If-Match: {{postmanAllocationLoanEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 49 | GET /api/v2/orgs/{organizationId}/allocations/{allocationId} | InventoryResource.allocationState | P3: 04 Requirements and allocation lifecycle / 061 Read the allocation state and its ETag | `—` | `—` | Collection scripts/common headers | 200 | — |
| 50 | GET /api/v2/orgs/{organizationId}/allocations | InventoryResource.allocationPage | P3: 04 Requirements and allocation lifecycle / 060 List pending allocations | `limit=50` | `—` | Collection scripts/common headers | 200 | — |
| 51 | POST /api/v2/orgs/{organizationId}/allocations | InventoryResource.createLinkedAllocation | P3: 04 Requirements and allocation lifecycle / 057 Create pending loan allocation | `—` | `{"operationId":"{{postmanOperationId}}","requirementId":"{{postmanRequirementReusable}}","borrowerMembershipId":"{{postmanOwnerMembership}}","quantity":2}` | Idempotency-Key: {{postmanOperationKey}} | 201 | — |
| 52 | GET /api/v2/orgs/{organizationId}/audit | ReportingResource.audit | P2: C6A-01 bounded audit | `limit=1` | `—` | Collection scripts/common headers | 200 | — |
| 53 | POST /api/v2/orgs/{organizationId}/borrowed-allocations/{allocationId}/revoke-sms-consent | InventoryResource.revokeBorrowerConsent | P3: 04 Requirements and allocation lifecycle / 065 Confirm borrowed resource reminder consent is revoked | `—` | `{"operationId":"{{postmanOperationId}}"}` | If-Match: {{postmanBorrowedEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 54 | GET /api/v2/orgs/{organizationId}/borrowed-allocations/{allocationId} | InventoryResource.borrowedDetail | P3: 04 Requirements and allocation lifecycle / 064 Read the borrower's detail with no contact fields | `—` | `—` | Collection scripts/common headers | 200 | — |
| 55 | GET /api/v2/orgs/{organizationId}/borrowed-allocations | InventoryResource.borrowedList | P3: 04 Requirements and allocation lifecycle / 063 List only the signed-in borrower's records | `limit=50` | `—` | Collection scripts/common headers | 200 | — |
| 56 | GET /api/v2/orgs/{organizationId}/borrowers | InventoryResource.borrowerOptions | P3: 02 Project ownership and version checks / 036 List active borrower membership options | `projectId={{postmanProject}}&limit=10` | `—` | Collection scripts/common headers | 200 | — |
| 57 | POST /api/v2/orgs/{organizationId}/exports | ReportingResource.export | P2: C6A-04 CSV resources | `—` | `{"format":"CSV","dataset":"RESOURCES"}` | Collection scripts/common headers | 200 | 400 |
| 58 | GET /api/v2/orgs/{organizationId}/operations/{operationId} | InventoryResource.operationReceipt | P3: 03 Resource versioning, stock and images / 040 Read the authorized receive operation receipt | `—` | `—` | Collection scripts/common headers | 200 | — |
| 59 | GET /api/v2/orgs/{organizationId}/projects/{projectId}/allocations | InventoryResource.projectAllocations | P3: 04 Requirements and allocation lifecycle / 062 List allocations linked to the specific project | `limit=50` | `—` | Collection scripts/common headers | 200 | — |
| 60 | POST /api/v2/orgs/{organizationId}/projects/{projectId}/delete | ProjectWorkResource.deleteProject | P3: 04 Requirements and allocation lifecycle / 055 Delete the now-empty project | `—` | `—` | If-Match: {{postmanDeleteProjectEtag}} | 200 | — |
| 61 | POST /api/v2/orgs/{organizationId}/projects/{projectId}/lead-assignment | InventoryResource.assignLead | P3: 02 Project ownership and version checks / 035 Assign the eligible LEAD to this project | `—` | `{"operationId":"{{postmanOperationId}}","leadMembershipId":"{{postmanLeadMembership}}"}` | If-Match: {{postmanProjectEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 62 | GET /api/v2/orgs/{organizationId}/projects/{projectId}/lead-options | InventoryResource.leadOptions | P3: 02 Project ownership and version checks / 034 List active LEAD options | `limit=10` | `—` | Collection scripts/common headers | 200 | — |
| 63 | POST /api/v2/orgs/{organizationId}/projects/{projectId}/update | ProjectWorkResource.updateProject | P3: 02 Project ownership and version checks / 031 Update the project with its strong If-Match | `—` | `{"name":"Postman {{postmanRun}} updated loan project","startAt":"{{postmanStart}}","endAt":"{{postmanEnd}}"}` | If-Match: {{postmanProjectEtag}} | 200 | 412 |
| 64 | GET /api/v2/orgs/{organizationId}/projects/{projectId} | InventoryResource.projectAccess | P3: 02 Project ownership and version checks / 029 Read a project and capture its version | `—` | `—` | Collection scripts/common headers | 200 | 404 |
| 65 | GET /api/v2/orgs/{organizationId}/projects | ProjectWorkResource.projects | P3: 02 Project ownership and version checks / 028 List visible versioned projects | `limit=50` | `—` | Collection scripts/common headers | 200 | 400 |
| 66 | POST /api/v2/orgs/{organizationId}/requirements/{requirementId}/delete | ProjectWorkResource.deleteRequirement | P3: 04 Requirements and allocation lifecycle / 053 Delete the unreferenced spare requirement | `—` | `—` | If-Match: {{postmanRequirementDeleteEtag}} | 200 | — |
| 67 | POST /api/v2/orgs/{organizationId}/requirements/{requirementId}/update | ProjectWorkResource.updateRequirement | P3: 04 Requirements and allocation lifecycle / 051 Update required reusable quantity | `—` | `{"quantity":8}` | If-Match: {{postmanRequirementReusableEtag}} | 200 | — |
| 68 | GET /api/v2/orgs/{organizationId}/requirements/{requirementId} | ProjectWorkResource.requirement | P3: 04 Requirements and allocation lifecycle / 050 Read a versioned requirement | `—` | `—` | Collection scripts/common headers | 200 | — |
| 69 | GET /api/v2/orgs/{organizationId}/requirements | ProjectWorkResource.requirements | P3: 04 Requirements and allocation lifecycle / 052 List requirements scoped to the selected project | `projectId={{postmanProject}}&limit=50` | `—` | Collection scripts/common headers | 200 | — |
| 70 | POST /api/v2/orgs/{organizationId}/requirements | ProjectWorkResource.createRequirement | P3: 04 Requirements and allocation lifecycle / 047 Create reusable requirement | `—` | `{"projectId":"{{postmanProject}}","resourceId":"{{postmanReusable}}","quantity":6}` | Collection scripts/common headers | 201 | — |
| 71 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/adjust | InventoryResource.adjust | P3: 03 Resource versioning, stock and images / 041 Adjust reusable stock total from fifteen to twenty | `—` | `{"operationId":"{{postmanOperationId}}","newTotalQuantity":20}` | If-Match: {{postmanResourceEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 72 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/image/delete | InventoryResource.removeResourceImage | P3: 03 Resource versioning, stock and images / 045 Delete the resource image with its current ETag | `—` | `—` | If-Match: {{postmanResourceEtag}} | 200 | — |
| 73 | GET /api/v2/orgs/{organizationId}/resources/{resourceId}/movements | InventoryResource.movements | P3: 03 Resource versioning, stock and images / 042 Read the movements ledger for the resource | `limit=25` | `—` | Collection scripts/common headers | 200 | — |
| 74 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/receive | InventoryResource.receive | P3: 03 Resource versioning, stock and images / 039 Receive five reusable units | `—` | `{"operationId":"{{postmanOperationId}}","quantity":5}` | If-Match: {{postmanResourceEtag}}; Idempotency-Key: {{postmanOperationKey}} | 201 | — |
| 75 | GET /api/v2/orgs/{organizationId}/resources/{resourceId} | InventoryResource.resourceState | P3: 03 Resource versioning, stock and images / 038 Read exact reusable state and ETag | `—` | `—` | Collection scripts/common headers | 200 | — |
| 76 | GET /api/v2/orgs/{organizationId}/resources | InventoryResource.resourcePage | P3: 03 Resource versioning, stock and images / 037 List inventory resources | `limit=50` | `—` | Collection scripts/common headers | 200 | — |
| 77 | POST /api/v2/orgs/{orgId}/accept-transfer | C1GovernanceResource.acceptTransfer | P3: 07 Ownership transfer in the disposable organization / 124 Accept ownership as the designated recipient | `—` | `{"transferId":"{{postmanTransfer}}"}` | If-Match: {{postmanTransferEtag}} | 200 | — |
| 78 | POST /api/v2/orgs/{orgId}/invitations/{invitationId}/revoke | C1GovernanceResource.revokeInvitation | P3: 06 Governance, recovery and account lifecycle / 083 Revoke the unused invitation | `—` | `—` | If-Match: {{postmanRevokeInviteEtag}} | 200 | — |
| 79 | POST /api/v2/orgs/{orgId}/invitations | C1GovernanceResource.invite | P3: 02 Project ownership and version checks / 017 Issue a fictional LEAD invitation | `—` | `{"role":"LEAD"}` | Collection scripts/common headers | 201 | — |
| 80 | POST /api/v2/orgs/{orgId}/members/{memberId}/role | C1GovernanceResource.changeRole | P3: 06 Governance, recovery and account lifecycle / 084 Change the fictional LEAD membership to MEMBER | `—` | `{"role":"MEMBER"}` | If-Match: {{postmanLeadMembershipEtag}} | 200 | — |
| 81 | POST /api/v2/orgs/{orgId}/members/{memberId}/suspend | C1GovernanceResource.suspend | P3: 06 Governance, recovery and account lifecycle / 085 Suspend the changed membership | `—` | `—` | If-Match: {{postmanLeadMembershipEtag}} | 200 | — |
| 82 | GET /api/v2/orgs/{orgId}/members | C1GovernanceResource.members | P3: 06 Governance, recovery and account lifecycle / 081 List active organization members | `limit=20` | `—` | Collection scripts/common headers | 200 | 403 |
| 83 | POST /api/v2/orgs/{orgId}/transfer-ownership | C1GovernanceResource.startTransfer | P3: 07 Ownership transfer in the disposable organization / 115 Start a transfer to the generated ADMIN | `—` | `{{postmanIdentityRequest}}` | Collection scripts/common headers | 201 | — |
| 84 | POST /api/v2/orgs/{orgId}/transfers/{transferId}/revoke | C1GovernanceResource.revokeTransfer | P3: 07 Ownership transfer in the disposable organization / 116 Revoke the first pending transfer | `—` | `—` | If-Match: {{postmanTransferEtag}} | 200 | — |
| 85 | GET /api/v2/orgs | C1SessionResource.organizations | P2: AUTH-03 organizations | `—` | `—` | Collection scripts/common headers | 200 | — |
| 86 | POST /api/v2/session/active-org | C1SessionResource.activeOrganization | P2: AUTH-04 select workspace | `—` | `{"organizationId":"{{organizationId}}"}` | Collection scripts/common headers | 200 | — |
| 87 | GET /api/v2/session | C1SessionResource.session | P3: 01 Session and local fixtures / 007 Read current session | `—` | `—` | Collection scripts/common headers | 200 | — |
| 88 | GET /api/v2/workspace/allocations | WorkspacePageResource.allocations | P3: 05 Workspace projections / 080 Page allocations with actual workspace filters | `limit=10&projectId={{postmanNumericProjectMain}}&status=RETURNED` | `—` | Collection scripts/common headers | 200 | — |
| 89 | GET /api/v2/workspace/departments | WorkspacePageResource.departments | P3: 05 Workspace projections / 076 Page departments with actual workspace filters | `limit=10&search=Postman%20{{postmanRun}}` | `—` | Collection scripts/common headers | 200 | — |
| 90 | GET /api/v2/workspace/overview | WorkspacePageResource.overview | P3: 05 Workspace projections / 075 Read organization overview | `—` | `—` | Collection scripts/common headers | 200 | — |
| 91 | GET /api/v2/workspace/projects | WorkspacePageResource.projects | P3: 05 Workspace projections / 077 Page projects with actual workspace filters | `limit=10&departmentId={{postmanNumericDepartment}}&period=ACTIVE` | `—` | Collection scripts/common headers | 200 | — |
| 92 | GET /api/v2/workspace/requirements | WorkspacePageResource.requirements | P3: 05 Workspace projections / 079 Page requirements with actual workspace filters | `limit=10&projectId={{postmanNumericProjectMain}}` | `—` | Collection scripts/common headers | 200 | — |
| 93 | GET /api/v2/workspace/resources | WorkspacePageResource.resources | P3: 05 Workspace projections / 078 Page resources with actual workspace filters | `limit=10&type=REUSABLE&search=Postman%20{{postmanRun}}` | `—` | Collection scripts/common headers | 200 | 403 |
| 94 | GET /api/v2/orgs/{organizationId}/catalog/{resourceId} | CpxCatalogResource.detail | P4: 04 Member self-service and scoped authorization / 049a Read the authorized resource detail by its public UUID | `—` | `—` | Collection scripts/common headers | 200 | — |
| 95 | GET /api/v2/orgs/{organizationId}/catalog/{resourceId}/image | CpxCatalogResource.image | P4: 04 Member self-service and scoped authorization / 049b Read the catalog image as the affiliated member | `—` | `—` | Collection scripts/common headers | 200 | — |
| 96 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/image | CpxCatalogResource.uploadImage | P4: 02 Department stewardship and minimized catalogs / 016a Upload the fictional catalog PNG with its current version | `—` | `file: file (postman/fixtures/academic-demo-image.png)` | If-Match: {{postmanResourceEtag}} | 200 | — |
| 97 | GET /api/v2/orgs/{organizationId}/inbox | CpxRequestResource.inbox | P4: 04 Member self-service and scoped authorization / 069a Read the member's personal request inbox | `—` | `—` | Collection scripts/common headers | 200 | — |
| 98 | GET /api/v2/orgs/{organizationId}/resources/{resourceId}/reservation-forecast | CpxForecastResource.forecast | P4: 05 Issued custody, date-specific forecast and scoped reports / 094 Forecast availability against the approved commitment | `startAt={{postmanForecastStart}}&endAt={{postmanForecastEnd}}` | `—` | Collection scripts/common headers | 200 | — |
| 99 | GET /api/v2/orgs/{organizationId}/allocations/{allocationId}/settlements | CpxSettlementResource.custody | P4: 05 Issued custody, date-specific forecast and scoped reports / 096 Read issued and outstanding custody | `—` | `—` | Collection scripts/common headers | 200 | — |
| 100 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/settlements | CpxSettlementResource.settle | P4: 05 Issued custody, date-specific forecast and scoped reports / 097 Return two usable units | `—` | `{"operationId":"{{postmanOperationId}}","kind":"RETURN_USABLE","quantity":2}` | If-Match: {{postmanSettlementEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 101 | POST /api/v2/orgs/{organizationId}/reports/export | CpxReportsResource.export | P4: 05 Issued custody, date-specific forecast and scoped reports / 102 Download a scoped stock reconciliation JSON report | `—` | `{"schemaVersion":1,"dataset":"STOCK_RECONCILIATION","format":"TENANT_JSON","limit":20}` | Collection scripts/common headers | 200 | — |
| 102 | POST /api/v2/orgs/{organizationId}/resource-imports/preview | CpxResourceImportResource.preview | P4: 06 Atomic CSV onboarding and durable receipt / 103 Preview two validated fictional CSV rows | `—` | `file: file (postman/fixtures/cpx-resource-import.csv)` | Collection scripts/common headers | 200 | — |
| 103 | POST /api/v2/orgs/{organizationId}/resource-imports | CpxResourceImportResource.commit | P4: 06 Atomic CSV onboarding and durable receipt / 104 Commit the exact CSV preview atomically | `—` | `file: file (postman/fixtures/cpx-resource-import.csv); operationId: {{postmanOperationId}}; previewDigest: {{postmanImportDigest}}` | Idempotency-Key: {{postmanOperationKey}} | 201 | — |
| 104 | GET /api/v2/orgs/{organizationId}/resource-imports/{operationId} | CpxResourceImportResource.receipt | P4: 06 Atomic CSV onboarding and durable receipt / 105 Read the durable receipt for the same two resource IDs | `—` | `—` | Collection scripts/common headers | 200 | — |
| 105 | GET /api/v2/orgs/{organizationId}/members/{membershipId}/department | CpxCatalogResource.memberDepartment | P4: 02 Department stewardship and minimized catalogs / 033 Read the member's version and unassigned home | `—` | `—` | Collection scripts/common headers | 200 | — |
| 106 | POST /api/v2/orgs/{organizationId}/members/{membershipId}/department | CpxCatalogResource.updateDepartment | P4: 02 Department stewardship and minimized catalogs / 034 Assign the member to their home department | `—` | `{"operationId":"{{postmanOperationId}}","departmentId":{{postmanNumericHome}}}` | If-Match: {{postmanMemberEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 107 | GET /api/v2/orgs/{organizationId}/catalog | CpxCatalogResource.catalog | P4: 02 Department stewardship and minimized catalogs / 023 Browse only shared items as an unassigned member | `limit=20&search=CPX%20{{postmanRun}}` | `—` | Collection scripts/common headers | 200 | — |
| 108 | GET /api/v2/orgs/{organizationId}/my-department | CpxCatalogResource.myDepartment | P4: 01 Start the isolated candidate and create course fixtures / 007 Read the owner's department affiliation | `—` | `—` | Collection scripts/common headers | 200 | — |
| 109 | GET /api/v2/orgs/{organizationId}/resources/{resourceId}/metadata | CpxCatalogResource.metadata | P4: 02 Department stewardship and minimized catalogs / 015 Read versioned stock-officer metadata | `—` | `—` | Collection scripts/common headers | 200 | 403 |
| 110 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/metadata | CpxCatalogResource.updateMetadata | P4: 02 Department stewardship and minimized catalogs / 016 Set the steward and resource metadata | `—` | `{"operationId":"{{postmanOperationId}}","departmentId":{{postmanNumericSteward}},"category":"Workshop","unit":"kit","location":"Fictional cabinet","description":"Fictional loan equipment"}` | If-Match: {{postmanResourceEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 111 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/archive | CpxCatalogResource.archive | P4: 03 Resource archive and restore / 037 Archive the unused resource | `—` | `{"operationId":"{{postmanOperationId}}"}` | If-Match: {{postmanSpareEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | 409 |
| 112 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/unarchive | CpxCatalogResource.restore | P4: 03 Resource archive and restore / 040 Restore the unused resource | `—` | `{"operationId":"{{postmanOperationId}}"}` | If-Match: {{postmanSpareEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 113 | GET /api/v2/orgs/{organizationId}/requestable-projects | CpxRequestResource.projects | P4: 04 Member self-service and scoped authorization / 050 Check affiliation alone grants no project request rights | `limit=20` | `—` | Collection scripts/common headers | 200 | — |
| 114 | GET /api/v2/orgs/{organizationId}/requestable-requirements | CpxRequestResource.requirements | P4: 04 Member self-service and scoped authorization / 066 List the six-unit requestable requirement | `projectId={{postmanProject}}&limit=20` | `—` | Collection scripts/common headers | 200 | 404 |
| 115 | GET /api/v2/orgs/{organizationId}/my-requests | CpxRequestResource.ownRequests | P4: 04 Member self-service and scoped authorization / 069 List only the member's two requests | `limit=20` | `—` | Collection scripts/common headers | 200 | — |
| 116 | GET /api/v2/orgs/{organizationId}/projects/{projectId}/request-membership | CpxRequestResource.entitlement | P4: 04 Member self-service and scoped authorization / 041 Read the member's request entitlement and project version | `membershipId={{postmanMemberMembership}}` | `—` | Collection scripts/common headers | 200 | — |
| 117 | POST /api/v2/orgs/{organizationId}/projects/{projectId}/request-membership | CpxRequestResource.changeEntitlement | P4: 04 Member self-service and scoped authorization / 058 Grant the member access to request against this project | `—` | `{"operationId":"{{postmanOperationId}}","membershipId":"{{postmanMemberMembership}}","granted":true}` | If-Match: {{postmanEntitlementEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 118 | POST /api/v2/orgs/{organizationId}/self-requests | CpxRequestResource.create | P4: 04 Member self-service and scoped authorization / 067 Create the cancel pending self-request | `—` | `{"operationId":"{{postmanOperationId}}","requirementId":"{{postmanRequirement}}","quantity":1}` | Idempotency-Key: {{postmanOperationKey}} | 201 | 404 |
| 119 | POST /api/v2/orgs/{organizationId}/self-requests/{requestId}/cancel | CpxRequestResource.cancel | P4: 04 Member self-service and scoped authorization / 085 Cancel the member's own pending request after revocation | `—` | `{"operationId":"{{postmanOperationId}}"}` | If-Match: {{postmanRequestCancelEtag}}; Idempotency-Key: {{postmanOperationKey}} | 200 | — |
| 120 | GET /api/v2/orgs/{orgId}/invitations | C1GovernanceResource.invitations | P4: 02 Department stewardship and minimized catalogs / 018 List invitations by effective status without secrets | `status=INVITED&limit=20` | `—` | Collection scripts/common headers | 200 | 403 |
| 121 | GET /api/v2/orgs/{orgId}/transfers/pending | C1GovernanceResource.pendingTransfer | P4: 07 Discover and revoke a fictional pending transfer / 118 Discover the pending transfer as its owner | `—` | `—` | Collection scripts/common headers | 200 | — |

## Appendix B — data dictionary, repository methods and migration reference
Integrate the full physical column/Java entity/repository method sections of Report221 into the final PDF, with internal headings and exact paths relative to Software. The draft references this material here to avoid duplicate divergent tables. 
## Appendix C — source and evidence reconciliation (editor-only; remove internal handoff navigation from rendered professor guide)
Supersedes Report200's two-edition guide for academic delivery under Report214. Report200 actual manuscript blob 82acfde003751dc03d93dac20481c106d189c7b9 L1–641, especially L332–465 inspected; retain applicable Extended C content, no frozen-A steps or evidence transferred. Report211 is historical A artifact receipt only; Report217 local candidate drafts not accessible here. Source refs: application.properties 4b04be25f2613e95ab49be4a1ed9f6458a06c86c; C1Application 208636638cf43e89e961eeafc443ba8f5200da30; CpxCandidateSchema b9a6d61fcb60ba629d37558e2c203a9b50ce66bc; native fixture 1e5530583ccca15c170541570db4fa69440d8e64; frontend package 433be4def43abbba0effa56d7682cf493018ed22. Input inventory/collection blobs: 714df9c03260e0fe35679e14e6685a755e382950, e50fae307761fa7b44ff79fda94af69f86a94e4f, e6c61a10adbfa54a140c493d97b48b36b6c56e39, 0c21fd2a53f1b6a25517a492708bbd0850440b84, a2be79713becb6a0cc259bdad10e881087e0649f, 1953eaea7dec18eb54f3ba5410c903643de91045. Report220 all-route map and Report221 data dictionary authoritative within reviewed scope. No new native test, PDF render or application mutation. Final exact package paths, setup wrapper/fixture access, complete noncore outputs/error/SQL effects, actual screenshots and any approved fixes must be reconciled locally before release. Do not include private logs/credentials/internal engineering reports in professor package.
