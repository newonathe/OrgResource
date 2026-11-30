# OrgResource Project Guide
Student Organization Resource Planning and Allocation System · Enterprise Systems Programming

Integrated source-bound manuscript for the sole final software. Final delivery requires the actual exported project, local verification, student review and rendered PDF. Examples below are proposed fictional exercises; expected outcomes are not observations. Source revision d3b5aa746ef6052d63e075a52b80559ccff5386f.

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
This invokes C1Application.offlineBootstrap and C1BootstrapService, not a fabricated @PostConstruct initializer. Normal Flyway baseline applies V1–V7 and Hibernate validates. Capture schema and counts without showing the recovery codes printed once. The bootstrap refuses an existing organization/account; do not repeat it to restart the app. Restore EXT_DB_USER/PASSWORD to runtime credentials. Replicate the existing fictional fixture's table grants: stock_movement and audit_event SELECT,INSERT; flyway_schema_history SELECT; other original V7 tables SELECT,INSERT,UPDATE,DELETE. These are fixture grants, not a new production least-privilege attestation. DDL privileges stay with the separate migration user. Execute SHOW GRANTS for the actual scoped accounts in the verified instance, and do not expose credentials. The V8/V10 grants below are separate.

### 3.2 Prepare the complete candidate schema
Stop owned application before offline migration. Set CPX_MIGRATION_URL to exact loopback JDBC URL matching the schema pattern, CPX_MIGRATION_USER/PASSWORD to scoped DDL credentials, CPX_MIGRATION_SERVER_UUID to actual checked UUID and CPX_MIGRATION_CONFIRM to MIGRATE FICTIONAL followed by a space and exact schema name. The command refuses wrong UUID, non-MySQL8.0, incorrect URL/name/confirmation and migration history below V7.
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
Department one-to-many Project; Project one-to-many ResourceRequirement; Resource one-to-many ResourceRequirement; ResourceRequirement one-to-many Allocation. The four Java ManyToOne associations use scoped composite joins. Organization identity is a common tenant boundary. The five original classes plus eight identity/governance JPA classes are mapped; expected physical schema has 20 tables. Stock history and transient receipts are JDBC-managed, session tables framework-managed, project entitlement/import receipt JDBC-managed, and Flyway history migration-managed. Appendix B contains the source-derived field/type/nullability crosswalk, 116 repository method declarations and 11 migration locators.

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
Additional baseline governance, identity, stock, project and reporting operations are in Appendices A and C. For each use actual source/method rather than generic assumed behavior. CPX resource/controller sources inspected at d3b5aa746ef6052d63e075a52b80559ccff5386f: CpxCatalogResource c592225b, CpxRequestResource 29d8dd68, CpxForecastResource 647dcdc0, CpxSettlementResource 7661c796, CpxReportsResource 6efa4337, CpxResourceImportResource a3a2958e, C1GovernanceResource 3dcb4a11. Report218/219/221 describe directed residuals; no production readiness claim.

## 10. Scheduling, Retrofit and images
C1Application.WebScheduling enables scheduling only for servlet runtime. C1ReminderScheduler.scheduledReminderTick uses fixed delay default60000ms; samples Manila/business clocks, expires eligible commitments, recovers stale claims and prunes completed expired transient receipts. If reminder enabled in controlled fixture, selects due ISSUED reusable consented allocations within 24h; C3ReminderService claims, prepares and authorizes, dispatcher sends after claim transactions, records result. C3ReminderTransport uses FAKE_TWILIO or TWILIO_VIRTUAL loopback-only Retrofit; TwilioMessagesApi POST form To,From,Body and Gson response. Default DISABLED; show actual local protocol only if fixture is available. Never show keys/phone or claim delivered SMS; instructor acceptance of loopback external-service substitute remains unconfirmed. 
Upload synthetic PNG/JPEG via file multipart (maximum 2,097,152 bytes and 16,777,216 pixels); source ResourceResource handles bounded stream, service validates/stores MEDIUMBLOB plus MIME; GET returns raw bytes and no-store/nosniff. Demonstrate HTTP response, SQL OCTET_LENGTH and UI; do not expose raw BLOB. Image/QR links require scoped authenticated access. Actual QR decode remains outstanding despite reported packaged browser flow.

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
P1–P4 are the four collection files in the following order. Each line names one representative request case (prefer explicit 2xx case), exact source method, request query/body and direct headers, and literal status assertions found across matching cases. Expected codes are test definitions, not new observed results. A dash in negative column means no explicit literal captured by this extraction, not absence of error cases. Other assertions and collection pre-request scripts remain authoritative for dynamic bodies, generated IDs, cookies, CSRF and header setup. Body and query contain fixture variables, not ready-to-send literals. Read outputs in the actual named case and source DTO; Response families, scope, main data effects and refusal categories appear in Appendix C; exact runtime results and exhaustive error coverage remain subject to final verification. This appendix retains all signatures without pretending exhaustive semantic review.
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

## Physical schema and Java entities
Expected 20 physical tables from 19 explicit CREATE TABLE statements in V1–V11 plus Flyway-managed history. 13 JPA classes inspected: 5 domain + 8 identity/governance; 6 further application/framework tables and Flyway history. V8/V10 each add one table; V7-only recovery tooling does not yet qualify V11. This is a source-derived schema, not an actual SHOW TABLES. JDBC-owned fields/table rows are not additional JPA classes.

### Final physical column reference
Notation: ? nullable, all others NOT NULL unless noted; id BIGINT auto-increment PK where present, UUID BINARY(16), hash BINARY(32), time DATETIME(6), version BIGINT default0. This is a compact field/type/nullability crosswalk, not a complete executable DDL replacement; exact constraints/defaults/collation/indexes in linked migrations.

| Table | Physical columns after V11 | Purpose and important constraints |
|---|---|---|
| department | id, organization_id BIGINT, name/name_key VARCHAR(100), version | Scoped team; unique org/name_key and id/org. |
| project | id, organization_id/department_id BIGINT, name VARCHAR(100), start_at/end_at time, version, public_id UUID, lead_membership_id BIGINT? | Activity window end>start; composite department and member FK; public UUID unique. |
| resource | id, organization_id BIGINT, name/name_key VARCHAR(100), type VARCHAR(20), total_quantity INT, version, public_id UUID, image_bytes MEDIUMBLOB?, image_content_type VARCHAR(16)?, steward_department_id BIGINT?, unit_label VARCHAR(32)?, category VARCHAR(80)?, location_label VARCHAR(120)?, description VARCHAR(500)?, archived_at time? | Reusable/consumable pool; scoped names, stock 0–1M, image MIME/bytes consistency, scoped steward FK. |
| resource_requirement | id, organization_id/project_id/resource_id BIGINT, quantity INT, version, public_id UUID | One resource per project within org; quantity 1–1M; composite FKs. |
| allocation | id, organization_id/requirement_id/resource_id BIGINT, quantity INT, borrower_name VARCHAR(120), sms_consent BOOLEAN default false, status VARCHAR(20), created_at time, approved_at/issued_at/cancelled_at/returned_at/consumed_at time?, version, public_id UUID, phone_ciphertext VARBINARY(512)?, phone_nonce BINARY(12)?, phone_key_id VARCHAR(64)?, cancellation_reason VARCHAR(24)?, reminder_claimed_at time?, reminder_outcome VARCHAR(24) default NONE, reminder_http_status INT?, provider_message_sid VARCHAR(64)?, borrower_membership_id/requested_by_membership_id BIGINT?, self_request_operation_id UUID? | Quantity 1–1M, scoped FKs, consent envelope, allowed cancellation and reminder outcomes; V11 status includes SETTLED_WITH_LOSS; self-request identity unique per org. Plain phone_number removed V4. |
| organization | id, public_id UUID, slug VARCHAR(64), display_name VARCHAR(120), status VARCHAR(16), version, created_at/updated_at time, demo_dataset_id VARCHAR(96)?, demo_reference_key VARCHAR(128)?, demo_source_sha/demo_plan_sha CHAR(64)?, demo_as_of DATE? | ACTIVE/FROZEN; unique slug/public UUID, provenance all-null or all-present. |
| user_account | id, public_id UUID, username_key VARCHAR(64), display_name VARCHAR(120), status VARCHAR(16), credential_version BIGINT default0, version, created_at/updated_at time | ACTIVE/DISABLED; unique username/public ID, nonnegative credential version. |
| local_credential | user_id BIGINT PK, password_hash VARCHAR(255), changed_at time | One hashed password record per user; RESTRICT FK. |
| account_recovery_code | id, user_id BIGINT, code_hash hash, batch_id UUID, created_at/expires_at time, used_at/revoked_at time? | Unique hash; expiry>creation; single-use/revocation lifecycle. |
| membership | id, public_id UUID, org_id/user_id BIGINT, role/status VARCHAR(16), version, created_at/updated_at time, primary_department_id BIGINT? | Unique org/user and scoped id, OWNER/ADMIN/CUSTODIAN/LEAD/MEMBER; ACTIVE/SUSPENDED/LEFT; scoped home department. |
| invitation | id, public_id UUID, org_id/invited_by_membership_id BIGINT, role VARCHAR(16), token_hash hash, status VARCHAR(16), accepted_by_user_id BIGINT?, expires_at time, version, created_at/updated_at time | Unique token hash; allowed non-owner roles; INVITED/ACCEPTED/REVOKED/EXPIRED; scoped grantor. |
| ownership_transfer | id, public_id UUID, org_id/from_membership_id/to_membership_id BIGINT, status VARCHAR(16), pending_org_id BIGINT generated nullable, version, expires_at/created_at time, accepted_at time? | Unique pending org; distinct members; PENDING/ACCEPTED/REVOKED/EXPIRED. |
| audit_event | id, org_id/actor_user_id BIGINT?, action VARCHAR(64), target_type VARCHAR(40), target_id VARCHAR(64)?, outcome VARCHAR(16), request_id VARCHAR(36), created_at time | Append-only audit; SUCCESS/DENIED/FAILURE permitted by DDL, actual C1AuditService appends SUCCESS. |
| stock_movement | id, public_id UUID, organization_id/resource_id BIGINT, allocation_id BIGINT?, actor_membership_id BIGINT, operation_public_id UUID, request_fingerprint hash, kind VARCHAR(24), quantity INT, delta_total/delta_issued BIGINT, occurred_at time, singleton_kind VARCHAR(24) generated nullable | Append-only; unique org/operation; original singleton movement uniqueness, repeatable partial settlements; signed-delta constraints; scoped allocation/resource/actor FKs. |
| idempotency_key | id, organization_id/actor_user_id BIGINT, route_fingerprint VARCHAR(160), key_hash/body_hash hash, state VARCHAR(16), operation_public_id UUID, http_status SMALLINT, response_json JSON, response_etag VARCHAR(64)?, created_at/expires_at time | Unique org/actor/route/key and org/operation; PROCESSING/COMPLETED; 2xx receipt status; expiry. |
| SPRING_SESSION | PRIMARY_ID CHAR(36) PK, SESSION_ID CHAR(36) unique, CREATION_TIME/LAST_ACCESS_TIME/EXPIRY_TIME BIGINT, MAX_INACTIVE_INTERVAL INT, PRINCIPAL_NAME VARCHAR(100)? | Spring Session JDBC, index expiry/principal. |
| SPRING_SESSION_ATTRIBUTES | SESSION_PRIMARY_ID CHAR(36), ATTRIBUTE_NAME VARCHAR(200), ATTRIBUTE_BYTES BLOB | Composite PK, parent FK ON DELETE CASCADE. |
| project_request_member | org_id/project_id/membership_id BIGINT | Composite PK, scoped project/member FKs RESTRICT. |
| cpx_resource_import | org_id BIGINT, operation_public_id UUID, actor_user_id BIGINT, key_hash/normalized_digest hash, format_version/created_count SMALLINT, resource_public_ids JSON, created_at time | PK org/operation, unique org/actor/key, format=1, count 1–1000, JSON array length matches count. |
| flyway_schema_history | Flyway-owned installed_rank, version, type, script, checksum, success and metadata; full library-generated DDL not in app migration files | Never hand-edit; validate packaged script history. Exact runtime DDL remains pending. |

### Java source navigation and field/type crosswalk
All paths under extended/backend/src/main/java/edu/orgresource/extended. SQL table above includes unmapped candidate/generated columns. Java Long IDs -> BIGINT; UUID -> BINARY(16); LocalDateTime -> DATETIME(6); LocalDate -> DATE; String/enum -> specified VARCHAR/CHAR; Integer -> INT; byte[] -> BLOB/BINARY/VARBINARY; boolean/Boolean -> BOOLEAN. JPA version long. Java relationship annotations in exact source; do not label JDBC metadata as fields.

| Entity path | Exact blob | Mapped fields / relationship |
|---|---|---|
| domain/Department.java | 133eb4e5f8735c04dafbcb61c8a7f5e58bba44c3 | id, organizationId, name, nameKey, version |
| domain/Project.java | 2c46b4219cf8bdc82b36d07934f51e23807a2928 | id, publicId, leadMembershipId?, organizationId, departmentId, department ManyToOne LAZY scoped composite join, name,startAt,endAt,version |
| domain/Resource.java | 63c000034a3f8c227de0a082013674e74454d481 | id,publicId,organizationId,name,nameKey,type,totalQuantity,version,imageBytes?,imageContentType?; V8 metadata JDBC-owned |
| domain/ResourceRequirement.java | 15843d263da711bc2c49a5997d9912408df5063a | id,publicId,organizationId,projectId,resourceId,project/resource ManyToOne LAZY scoped composite joins,quantity,version |
| domain/Allocation.java | c5d0d55706754da77af6e575e521d8ef5aeedf6c | id,publicId,organizationId,requirementId,resourceId,requirement ManyToOne LAZY scoped composite join,quantity,borrowerName,borrowerMembershipId?,requestedByMembershipId?,phoneCiphertext?,phoneNonce?,phoneKeyId?,smsConsent,status,createdAt,approvedAt?,issuedAt?,returnedAt?,consumedAt?,cancelledAt?,cancellationReason?,reminderClaimedAt?,reminderOutcome,reminderHttpStatus?,providerMessageSid?,version; self-request op JDBC-owned |
| identity/Organization.java | bcfee6814e2776b4647668acb15253eea3ac8904 | id,publicId,slug,displayName,status,version,createdAt,updatedAt,demoDatasetId?,demoReferenceKey?,demoSourceSha?,demoPlanSha?,demoAsOf? |
| identity/UserAccount.java | ed05ba13587c260fe6ce40341101fb72df204b2a | id,publicId,usernameKey,displayName,status,credentialVersion,version,createdAt,updatedAt |
| identity/LocalCredential.java | 7876eb2abe9c515340f8470103ba9aabb1fbb65c | userId PK,passwordHash,changedAt |
| identity/AccountRecoveryCode.java | 96ad8a21e9f46606e6e111d8626e132277428823 | id,userId,codeHash,batchId,createdAt,expiresAt,usedAt?,revokedAt? |
| identity/Membership.java | 181753b97dbbf273c2cf6ab65f6de522132bab56 | id,publicId,organizationId,userId,role,status,version,createdAt,updatedAt; V8 department JDBC-owned |
| identity/Invitation.java | 56f370384dd1306a4b254056cb5b15fd1378dcb8 | id,publicId,organizationId,invitedByMembershipId,role,tokenHash,status,acceptedByUserId?,expiresAt,version,createdAt,updatedAt |
| identity/OwnershipTransfer.java | bf44780f256836a870369b0b917f5d670c97116a | id,publicId,organizationId,fromMembershipId,toMembershipId,status,version,expiresAt,createdAt,acceptedAt?; generated pending_org_id not mapped |
| identity/AuditEvent.java | 22313fbc7ff8cc2ff1b0fa4265970c6ee44be6af | id,organizationId?,actorUserId?,action,targetType,targetId?,outcome,requestId,createdAt |

Source-derived field/annotation reference; actual runtime schema and complete input-DTO equivalence require verification. SQL migrations remain authoritative.

## Legitimate lifecycle and course demonstration
Five original domain entities retain runtime CRUD via the 28 core routes in this guide. C1Service 1db907daa084d0d586a8b65890c0b851cc2b1bc2 L68–200,265–384: department create/list/rename/delete unused; project create/list/update/delete unused, dates locked after historic approval; requirement create/list/update/delete unused, update requires unended project, quantity at least coverage and largest pending allocation. InventoryService 3b2b6e65cac7f6c22d96e37a86c84137ec121a58 L104–194,316–332: positive initial stock generates movement; update checks expectedTotalQuantity and commitments; resource delete active, zero stock, no image/requirement/history; allocation delete only never-approved PENDING/CANCELLED. Image and archive retain appropriate lifecycle, not arbitrary history deletion.

Safe proposed recording fixture: separate unused department/project/resource/requirement/allocation chain, zero initial stock, no image, future project, pending never-approved allocation; create/read all five, delete reverse dependency order allocation, requirement, resource, project, department. Verify SQL row absence and Postman/visible output. Positive stock scenario separate. Actual execution still required. Availability = total - effective unexpired approved holds - outstanding issued reusable custody; ledger checked (InventoryService L1083–1115; repository/StockCustodySql.java 3802293e8ba51e1082e8fd38c767a988ccd88af3 L7–10). Coverage distinct from availability; includes issued/returned/consumed/settled-with-loss and effective approved allocation quantities. Show counts and safe values, never credentials, raw recovery codes, session attributes, raw BLOBs or real contacts.

| Supporting table(s) | Legitimate creation/read/lifecycle, not public CRUD |
|---|---|
| organization | Offline bootstrap/guarded seed; membership-scoped account organization reads; no generic deletion. |
| user_account, local_credential | Bootstrap/invite redemption; current account/internal verification; password update/recover/disable. Hashes never exposed. |
| account_recovery_code | Onboarding/rotation creation, hashed lookup and transactional consumption/revocation. |
| membership, invitation, ownership_transfer | Governance scoped list/create/accept/revoke/status/expiry; home department assignment and lead/role constraints; history retained. |
| audit_event | Append through C1AuditService, scoped latest reads; no generic deletion. |
| stock_movement | Append in stock operations, movement read; permanent history. |
| idempotency_key | Temporary receipt claim/complete/read, prune completed expired receipts. |
| SPRING_SESSION, SPRING_SESSION_ATTRIBUTES | Framework login/logout/revocation/expiry and cascading child deletion. |
| project_request_member | CpxRequestService entitlement read/create/delete link, authorized and scoped. |
| cpx_resource_import | Atomic import creates durable actor-bound receipt; own receipt read, no generic delete. |
| flyway_schema_history | Managed by migration/validation; no generic API CRUD. |

Actual supporting source references: C1Component 21c8c61562a99809a7d24179da6776c4f2764a8d L36–66; identity/C1GovernanceService 245bf79f0648e3809c2b9248e41461eee72bd531 L120–149,276–345 and selected declarations; C1AccountService 62e0378e97b885d09300d2f887789fe574a24fb0 L41–101; C1SessionService 60ded261321d7b3ae0ab14c9b1b8447503bb109d selected declarations; C1AuditService 9a14b64379f00a57d4b01a60bec6c574e2ac2392 L24–38; service/CpxRequestService a0ae65098a892e1c8d5438f25941d94dc2f90374 selected L151–187; CpxResourceImportService a9f3f31b4970580a8b0af7c96ca2cd5fc50547d0 L70–118; prior Report218 and 220 source maps for remaining boundaries. Do not claim instructor accepts protected lifecycle as all-entity CRUD.

## Exact custom repository methods
116 top-level declarations in 13 interfaces, excluding inherited JpaRepository and nested projection getters. Exact signature/line ranges; bounded purpose from query/declaration, not all call sites. Inherited save, saveAndFlush, findById, findAll, count, delete, flush are not automatically public API. Distinguish derived names, @Query JPQL and native SQL in code; PESSIMISTIC_WRITE requires a transaction and authorization.
### repository/DepartmentRepository.java
Blob `ec303a013582033416a0003a7d69d01a08f86447`; 7 declared custom methods, full source read.

- L16–16: `List<Department> findByOrganizationIdOrderById(Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L17–17: `long countByOrganizationId(Long organizationId);` — Count matching named predicates.
- L18–18: `Optional<Department> findByIdAndOrganizationId(Long id, Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L19–19: `boolean existsByOrganizationIdAndNameKey(Long organizationId, String nameKey);` — Existence/uniqueness/dependency check by named fields.
- L20–20: `boolean existsByOrganizationIdAndNameKeyAndIdNot(Long organizationId, String nameKey, Long id);` — Existence/uniqueness/dependency check by named fields.
- L24–25: `List<Department> findWorkspacePage(@Param("org") long org, @Param("after") long after, @Param("search") String search, Pageable pageable);` — Organization-scoped cursor page using declared filters.
- L29–29: `Optional<Department> lockById(@Param("id") Long id, @Param("organizationId") Long organizationId);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.

### repository/ProjectRepository.java
Blob `6180547c1adf07853999fd1444def39f60a4c8f8`; 13 declared custom methods, full source read.

- L20–20: `List<Project> findByOrganizationIdOrderById(Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L22–22: `List<Project> findByOrganizationIdAndDepartmentIdOrderById(Long organizationId, Long departmentId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L24–24: `long countActiveWorkspaceProjects(@Param("org") long org, @Param("now") java.time.LocalDateTime now);` — Count projects with start <= now < end.
- L28–28: `List<Project> workspaceCalendar(@Param("org") long org, @Param("now") java.time.LocalDateTime now, Pageable pageable);` — Current/future project calendar.
- L30–30: `Optional<Project> findByIdAndOrganizationId(Long id, Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L32–32: `Optional<Project> findByPublicIdAndOrganizationId(UUID publicId, Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L48–49: `List<ProjectWorkRow> findProjectWorkPage(@Param("org") long org, @Param("lead") Long lead, @Param("after") long after, Pageable limit);` — Organization-scoped project-work page with optional lead/project filters.
- L53–53: `Optional<Project> lockByPublicId(@Param("publicId") UUID publicId, @Param("org") long organizationId);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L58–58: `int clearAssignments(@Param("org") long organizationId, @Param("member") long membershipId);` — Clear specified member lead assignments and increment versions.
- L66–68: `List<Project> findWorkspacePage(@Param("org") long org, @Param("after") long after, @Param("department") Long department, @Param("search") String search, @Param("period") String period, @Param("now") java.time.LocalDateTime now, Pageable pageable);` — Organization-scoped cursor page using declared filters.
- L72–72: `Optional<Project> lockById(@Param("id") Long id, @Param("organizationId") Long organizationId);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L74–74: `boolean existsByOrganizationIdAndDepartmentId(Long organizationId, Long departmentId);` — Existence/uniqueness/dependency check by named fields.
- L75–75: `boolean existsByDepartmentIdAndOrganizationId(Long departmentId, Long organizationId);` — Existence/uniqueness/dependency check by named fields.

### repository/ResourceRepository.java
Blob `b6bd12f6619d408a7f47e646956e46352c792b5c`; 11 declared custom methods, full source read.

- L17–17: `List<Resource> findByOrganizationIdOrderById(Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L18–18: `List<Resource> findByOrganizationIdAndTypeOrderById(Long organizationId, ResourceType type);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L20–20: `long countWorkspaceTypes(@Param("org") long org);` — Count distinct resource types.
- L22–22: `Optional<Resource> findByIdAndOrganizationId(Long id, Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L23–23: `Optional<Resource> findByPublicIdAndOrganizationId(java.util.UUID publicId, Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L24–24: `boolean existsByOrganizationIdAndNameKey(Long organizationId, String nameKey);` — Existence/uniqueness/dependency check by named fields.
- L25–25: `boolean existsByOrganizationIdAndNameKeyAndIdNot(Long organizationId, String nameKey, Long id);` — Existence/uniqueness/dependency check by named fields.
- L38–39: `List<WorkspaceRow> findWorkspacePage(@Param("org") long org, @Param("after") long after, @Param("type") ResourceType type, @Param("search") String search, Pageable pageable);` — Organization-scoped cursor page using declared filters.
- L43–43: `Optional<Resource> lockById(@Param("id") Long id, @Param("organizationId") Long organizationId);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L47–48: `Optional<Resource> lockByPublicIdAndOrganizationId(@Param("publicId") java.util.UUID publicId, @Param("organizationId") Long organizationId);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L56–59: `Long sumEffectiveHoldsAndIssuedCustody(@Param("resourceId") Long resourceId, @Param("organizationId") Long organizationId, @Param("sampledNow") java.time.LocalDateTime sampledNow, @Param("reusable") ResourceType reusable);` — Legacy whole-issued-quantity JPQL aggregate; not V11 ledger-aware availability. Call-site applicability unverified.

### repository/ResourceRequirementRepository.java
Blob `f2ff92fe759789657ef5f25555ce13caf1732f45`; 17 declared custom methods, full source read.

- L19–19: `Optional<ResourceRequirement> findByPublicIdAndOrganizationId(java.util.UUID publicId, Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L40–41: `List<ProjectWorkRow> findProjectWorkPage(@Param("org") long org, @Param("lead") Long lead, @Param("project") java.util.UUID project, @Param("after") long after, Pageable limit);` — Organization-scoped project-work page with optional lead/project filters.
- L44–45: `Optional<ProjectWorkRow> findProjectWorkRow(@Param("org") long org, @Param("lead") Long lead, @Param("publicId") java.util.UUID publicId);` — Requirement projection scoped by public ID and lead.
- L47–47: `List<ResourceRequirement> findByOrganizationIdOrderById(Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L49–49: `List<ResourceRequirement> findByOrganizationIdAndProjectIdOrderById(Long organizationId, Long projectId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L50–50: `Optional<ResourceRequirement> findByIdAndOrganizationId(Long id, Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L54–55: `Optional<ResourceRequirement> findDetailedByIdAndOrganizationId(@Param("id") Long id, @Param("organizationId") Long organizationId);` — Load scoped record and specified relationship graph.
- L77–78: `List<WorkspaceRow> findWorkspacePage(@Param("org") long org, @Param("after") long after, @Param("project") Long project, @Param("search") String search, Pageable pageable);` — Organization-scoped cursor page using declared filters.
- L81–81: `List<WorkspaceRow> findWorkspaceRelationships(@Param("org") long org, @Param("ids") List<Long> ids);` — Relationship display projections for requirement IDs.
- L85–85: `Optional<ResourceRequirement> lockById(@Param("id") Long id, @Param("organizationId") Long organizationId);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L87–87: `boolean existsByOrganizationIdAndProjectId(Long organizationId, Long projectId);` — Existence/uniqueness/dependency check by named fields.
- L88–88: `boolean existsByOrganizationIdAndResourceId(Long organizationId, Long resourceId);` — Existence/uniqueness/dependency check by named fields.
- L89–89: `boolean existsByOrganizationIdAndProjectIdAndResourceId(Long organizationId, Long projectId, Long resourceId);` — Existence/uniqueness/dependency check by named fields.
- L95–98: `Integer maxPendingQuantity(@Param("requirementId") Long requirementId, @Param("organizationId") Long organizationId, @Param("status") edu.orgresource.extended.domain.AllocationStatus status, @Param("sampledNow") java.time.LocalDateTime sampledNow);` — Largest pending allocation within an unended project.
- L109–111: `Long sumCoveredQuantity(@Param("requirementId") Long requirementId, @Param("organizationId") Long organizationId, @Param("sampledNow") java.time.LocalDateTime sampledNow);` — Sum covered requirement quantity, including settled-with-loss and effective approved allocations.
- L116–116: `long countWorkspaceShortages(@Param("org") long org, @Param("sampledNow") LocalDateTime sampledNow);` — Count requirements whose coverage is below quantity.
- L120–121: `List<Object[]> sumPageCoverage(@Param("ids") List<Long> ids, @Param("organizationId") long organizationId, @Param("sampledNow") LocalDateTime sampledNow);` — Coverage grouped by requirement ID.

### repository/AllocationRepository.java
Blob `5af71100369399897afb550b75fafd42aa86b95d`; 27 declared custom methods, full source read.

- L45–46: `List<BorrowedRow> findBorrowedPage(@Param("org") long org, @Param("member") long member, @Param("after") long after, Pageable limit);` — Page allocations for a specific borrower membership.
- L49–50: `Optional<BorrowedRow> findBorrowed(@Param("org") long org, @Param("member") long member, @Param("id") java.util.UUID id);` — Single allocation for a specific borrower membership.
- L72–73: `List<ProjectAllocationRow> findProjectAllocations(@Param("org") long org, @Param("project") long projectId, @Param("lead") Long lead, @Param("after") long after, Pageable limit);` — Project allocation page within organization and optional lead scope.
- L78–78: `List<Allocation> findByOrganizationIdAndRequirementIdOrderById(Long organizationId, Long requirementId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L80–80: `List<Allocation> findByOrganizationIdOrderById(Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L82–82: `List<Allocation> findByOrganizationIdAndStatusOrderById(Long organizationId, AllocationStatus status);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L84–85: `List<Allocation> findByOrganizationIdAndRequirementIdAndStatusOrderById(Long organizationId, Long requirementId, AllocationStatus status);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L98–100: `WorkspaceCounts countWorkspaceStatuses(@Param("org") long org, @Param("now") LocalDateTime now, @Param("pending") AllocationStatus pending, @Param("issued") AllocationStatus issued, @Param("consumed") AllocationStatus consumed);` — Count pending, issued, overdue and consumed allocation records, not units.
- L114–114: `List<WorkspaceRecent> workspaceRecent(@Param("org") long org, Pageable pageable);` — Recent allocation summaries by creation time and ID.
- L116–116: `boolean existsByOrganizationIdAndRequirementId(Long organizationId, Long requirementId);` — Existence/uniqueness/dependency check by named fields.
- L123–125: `List<Allocation> findWorkspacePage(@Param("org") long org, @Param("after") long after, @Param("requirement") Long requirement, @Param("project") Long project, @Param("status") AllocationStatus status, Pageable pageable);` — Organization-scoped cursor page using declared filters.
- L129–129: `Optional<Allocation> lockById(@Param("id") Long id);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L132–133: `Optional<Allocation> findDetailedByIdAndOrganizationId(@Param("id") Long id, @Param("organizationId") Long organizationId);` — Load scoped record and specified relationship graph.
- L140–140: `List<ExpiryCandidate> findExpiredCandidates(@Param("sampledNow") LocalDateTime sampledNow, Pageable pageable);` — Pending/approved allocation candidates whose project ended.
- L152–155: `List<ReminderCandidate> findReminderCandidates(@Param("sampledNow") LocalDateTime sampledNow, @Param("dueBefore") LocalDateTime dueBefore, @Param("availableKeyId") String availableKeyId, Pageable pageable);` — Issued reusable consented candidates in eligible reminder state and due window.
- L159–159: `List<ReminderCandidate> findStaleReminderClaims(@Param("cutoff") LocalDateTime cutoff, Pageable pageable);` — Old claimed/dispatching reminder candidates.
- L163–164: `long countHistoricallyApprovedByProject(@Param("organizationId") Long organizationId, @Param("projectId") Long projectId);` — Count non-null approvedAt records for project date guard.
- L165–165: `Optional<Allocation> findByIdAndOrganizationId(Long id, Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L166–166: `Optional<Allocation> findByPublicIdAndOrganizationId(java.util.UUID publicId, Long organizationId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L179–180: `Optional<OperationSnapshot> findOperationSnapshot(@Param("id") Long id, @Param("organizationId") Long organizationId);` — Resolve allocation/project/resource/requirement IDs and quantity before locking.
- L185–186: `Optional<OperationSnapshot> findOperationSnapshotByPublicId(@Param("publicId") java.util.UUID publicId, @Param("organizationId") Long organizationId);` — Same snapshot using public UUID.
- L190–190: `Optional<Allocation> lockById(@Param("id") Long id, @Param("organizationId") Long organizationId);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L194–195: `Optional<Allocation> lockByPublicIdAndOrganizationId(@Param("publicId") java.util.UUID publicId, @Param("organizationId") Long organizationId);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L203–203: `Integer outstandingCustody(@Param("org") long org, @Param("id") long id);` — Issued quantity minus partial settlement quantities.
- L220–221: `List<Object[]> findInventoryListBalances(@Param("organizationId") Long organizationId, @Param("sampledNow") LocalDateTime sampledNow);` — Ledger/active holds/outstanding custody aggregates for organization.
- L226–227: `List<Object[]> findInventoryPageBalances(@Param("organizationId") long organizationId, @Param("ids") List<Long> ids, @Param("sampledNow") LocalDateTime sampledNow);` — Ledger/active holds/outstanding custody aggregates for selected resource IDs.
- L231–233: `List<Allocation> findExpiredPending(@Param("organizationId") Long organizationId, @Param("pending") AllocationStatus pending, @Param("sampledNow") LocalDateTime sampledNow);` — Pending allocations in ended projects within organization.

### identity/OrganizationRepository.java
Blob `f9923608c33010ae9e9398fa7317df18826963ec`; 3 declared custom methods, full source read.

- L13–13: `Optional<Organization> findBySlug(String slug);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L14–14: `Optional<Organization> findByPublicId(java.util.UUID publicId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L17–17: `Optional<Organization> lockById(@Param("id") Long id);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.

### identity/UserAccountRepository.java
Blob `2201a8d7e736ef20b935b25b2c29db3cc78023cf`; 5 declared custom methods, full source read.

- L11–11: `Optional<UserAccount> findByUsernameKey(String usernameKey);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L12–12: `Optional<UserAccount> findByPublicId(java.util.UUID publicId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L15–15: `Optional<UserAccount> lockById(@Param("id") Long id);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L18–18: `Optional<UserAccount> lockByUsernameKey(@Param("usernameKey") String usernameKey);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L19–19: `long countById(Long id);` — Count matching named predicates.

### identity/MembershipRepository.java
Blob `cd56d069f1fa61cb6adf90138b74c6f8a8bc701c`; 11 declared custom methods, full source read.

- L23–25: `List<BorrowerRow> findBorrowerOptions(@Param("org") long organizationId, @Param("after") long after, @Param("search") String search, @Param("membershipStatus") Membership.Status membershipStatus, @Param("accountStatus") UserAccount.Status accountStatus, @Param("role") Membership.Role role, Pageable limit);` — Active member/account options with optional role/search.
- L27–27: `Optional<Membership> findByOrganizationIdAndUserId(Long organizationId, Long userId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L28–28: `Optional<Membership> findByOrganizationIdAndPublicId(Long organizationId, java.util.UUID publicId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L44–45: `List<AccountOrganizationRow> findAccountOrganizations(@Param("userId") long userId, @Param("status") Membership.Status status);` — Account's membership/organization summaries by status.
- L46–46: `List<Membership> findByOrganizationIdAndStatusOrderById(Long organizationId, Membership.Status status);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L49–49: `List<Membership> lockByOrganizationAndIds(@Param("org") Long orgId, @Param("ids") List<Long> ids);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L52–52: `Optional<Membership> lockByOrganizationAndUser(@Param("org") Long orgId, @Param("user") Long userId);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L54–55: `long countByOrganizationAndRoleAndStatus(@Param("org") Long orgId, @Param("role") Membership.Role role, @Param("status") Membership.Status status);` — Count memberships by role/status/org.
- L57–57: `List<Long> organizationIdsByUserAndStatus(@Param("user") Long userId, @Param("status") Membership.Status status);` — Organization IDs for user's memberships in status.
- L61–61: `long countEffectiveActiveOwners(@Param("org") Long organizationId);` — Count owners with active account and membership.
- L63–64: `List<Membership> findByOrganizationIdAndIdGreaterThanOrderById(Long organizationId, long afterId, org.springframework.data.domain.Pageable page);` — Retrieve matching records by named fields, ordering and page parameters where declared.

### identity/InvitationRepository.java
Blob `fd6c473e505d18e1197dc8f1b350edf85b5b1239`; 9 declared custom methods, full source read.

- L30–31: `Optional<Metadata> findMetadataCursor(@Param("org") long orgId, @Param("cursor") UUID cursor, @Param("roles") List<Membership.Role> roles);` — Invitation cursor restricted to permitted roles.
- L40–42: `List<Metadata> findMetadataPage(@Param("org") long orgId, @Param("after") long afterId, @Param("roles") List<Membership.Role> roles, @Param("status") Invitation.Status status, @Param("now") LocalDateTime now, @Param("includeElapsed") boolean includeElapsed, Pageable page);` — Invitation metadata page with role, status and expiry filters.
- L48–48: `java.util.Optional<Invitation> findByOrganizationIdAndPublicId(Long organizationId, java.util.UUID publicId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L49–49: `java.util.Optional<Invitation> findByTokenHash(byte[] hash);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L51–51: `Optional<LockTarget> findLockTargetByTokenHash(@Param("hash") byte[] hash);` — Resolve invitation ID/org before locking.
- L52–53: `java.util.List<Invitation> findTop100ByStatusAndExpiresAtLessThanEqualOrderByOrganizationIdAscIdAsc( Invitation.Status status, java.time.LocalDateTime expiresAt);` — Bounded expiry candidates by status/cutoff, ordered by org/ID.
- L56–56: `Optional<Invitation> lockById(@Param("id") Long id);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L59–59: `Optional<Invitation> lockByTokenHash(@Param("hash") byte[] hash);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L62–62: `Optional<Invitation> lockByOrgAndPublicId(@Param("org") Long orgId, @Param("id") java.util.UUID id);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.

### identity/OwnershipTransferRepository.java
Blob `5effdb71666a9b4bdadecb757b784a9e16f557ed`; 7 declared custom methods, full source read.

- L35–36: `Optional<PendingMetadata> findEligiblePendingMetadata(@Param("org") long orgId, @Param("actor") long membershipId, @Param("now") LocalDateTime now);` — Pending transfer visible to eligible sender or recipient.
- L38–38: `Optional<OwnershipTransfer> findByOrganizationIdAndPublicId(Long organizationId, java.util.UUID publicId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L39–39: `boolean existsByOrganizationIdAndStatus(Long organizationId, OwnershipTransfer.Status status);` — Existence/uniqueness/dependency check by named fields.
- L42–42: `List<OwnershipTransfer> lockPendingByOrganization(@Param("org") Long orgId);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L45–45: `Optional<OwnershipTransfer> lockByOrgAndPublicId(@Param("org") Long orgId, @Param("id") java.util.UUID id);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L46–47: `List<OwnershipTransfer> findTop100ByStatusAndExpiresAtLessThanEqualOrderByOrganizationIdAscIdAsc( OwnershipTransfer.Status status, java.time.LocalDateTime expiresAt);` — Bounded expiry candidates by status/cutoff, ordered by org/ID.
- L50–50: `Optional<OwnershipTransfer> lockById(@Param("id") Long id);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.

### identity/RecoveryCodeRepository.java
Blob `1eef69e4ec542432c0286d0ffeaa4153debec4af`; 3 declared custom methods, full source read.

- L14–14: `Optional<AccountRecoveryCode> lockByUserAndHash(@Param("userId") Long userId, @Param("hash") byte[] hash);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.
- L17–17: `List<AccountRecoveryCode> lockUnusedByUser(@Param("userId") Long userId);` — Lock unconsumed/unrevoked recovery records.
- L18–18: `long deleteByUserId(Long userId);` — Declared derived delete by account ID; no invocation/public permission inferred.

### identity/LocalCredentialRepository.java
Blob `867f68a12aabc428f41492f52b7bb7083d487d8d`; 2 declared custom methods, full source read.

- L11–11: `Optional<LocalCredential> findByUserId(Long userId);` — Retrieve matching records by named fields, ordering and page parameters where declared.
- L14–14: `Optional<LocalCredential> lockByUserId(@Param("userId") Long userId);` — Pessimistic write lock by declared key/scope; caller must enforce authorization.

### identity/AuditEventRepository.java
Blob `a1124c5797a59f200c3ffaa6daaaa205ebbcdc0f`; 1 declared custom methods, full source read.

- L7–7: `List<AuditEvent> findTop100ByOrganizationIdOrderByIdDesc(Long organizationId);` — Latest 100 scoped audit records.

## Exact migration authority
All 11 files under extended/backend/src/main/resources/db; baseline unchanged. Full DDL is authoritative over condensed dictionary; V8–V11 prior Report219 full exact reads.
- migration/V1__extended_c1_baseline.sql 22b1e0f589ab05d2b0721e5de39bb29b371a2382 L1–231: 13 tables.
- migration/V2__spring_session_jdbc_mysql.sql 4dd537e2bcfb22898fb144860cb5881afe904790 L1–25: 2 session tables.
- migration/V3__atomic_inventory_ledger.sql 37ce7fffc3a2a5aae6556aec22f5c8f7755b363c L1–112: guarded legacy upgrade, resource/allocation UUID and relationships, ledger and idempotency (2 tables).
- migration/V4__c3_contact_images_and_reminders.sql 56d09c0c7f46a23d0d29f8fd5eb236548e86f29d L1–47: legacy contact refusal, encrypted contacts, images/reminder state.
- migration/V5__c4_reminder_dispatch_boundary.sql ff9f7330de52b7f6aba6f4f21c29382896eeb5a5 L1–6: expanded reminder states.
- migration/V6__c8_project_leads_and_linked_borrowers.sql 187e5aeff4481d250db9e45f6f7d7cb685e683d4 L1–27: project/requirement UUIDs, scoped lead and borrower/requester.
- migration/V7__c8_local_demo_provenance.sql 7072ea7d77a7d8d4f03b790e5516e4f7fd470cb0 L1–13: org provenance.
- cpx-migration/V8__catalog_and_department_affiliation.sql 62ac313d9cdb820acd668f3dee28ef4093cc43f6 L1–32: catalog, department and project entitlement table.
- cpx-migration/V9__self_request_identity.sql 7256334a5409fc380113cc2b5fff43cb2f0c99c8 L1–4: durable request identity.
- cpx-migration/V10__durable_resource_import.sql 6433963f56e6830f42fe251bcde81bf99109ff29 L1–19: durable import receipt table.
- cpx-migration/V11__repeatable_stock_settlements.sql d17a516535ffdc9d565a5d69aa58dbddffcd6d24 L1–26: generated singleton constraint, partial settlements, status.
Actual SHOW CREATE TABLE and extracted final package schema proof pending.

## Appendix C — Additional 93 operation contracts

All rows describe the reviewed source contract and main refusal categories, not a complete error-code oracle or observed execution. Use Appendix A for inputs/headers and actual named Postman request assertions. JSON responses normally wrap data and requestId; direct DTO, raw file/bytes, 204 and stored receipt exceptions noted. Common guards apply only where implemented: authentication, origin/CSRF on writes, active membership, scope, frozen-state restriction, ETag and operation key. Read effects refer to business rows, not framework session updates. Main mutation effects omit framework-generated version/timestamp details unless material. Scope of candidate path selection varies by service; always select matching org in demonstration but do not claim universal equality enforcement. Generic status categories are not exact code promises. Retain actual returned response as evidence.

| Route | Java method | Successful response family | Scope | Main data effect | Main refusal or boundary |
|---|---|---|---|---|---|
| POST /api/v2/account/disable | C1SessionResource.disable | 204 empty | Own account, current password, owner guard | UPDATE account/status and revoke sessions | Protected owner/state conflict, invalid password |
| POST /api/v2/account/password | C1SessionResource.changePassword | 200 Message | Own account, current password | UPDATE local_credential, user_account credential/version; revoke prior sessions | 400 invalid,401 authentication |
| POST /api/v2/account/recovery-codes/rotate | C1SessionResource.rotateRecoveryCodes | 200 RecoveryCodes{codes} (private one-time) | Own account, current password | Revoke unused codes, INSERT new hashed codes | Invalid password/validation; never show codes |
| GET /api/v2/account | C1SessionResource.account | 200 AccountView | Authenticated own | Read safe account fields | 401 |
| GET /api/v2/auth/csrf | C1AuthResource.csrf | 200 Csrf{csrfToken} | Public session setup | Session/CSRF state; no business row | No business mutation |
| POST /api/v2/auth/login | C1AuthResource.login | 200 LoginResult{session,csrfToken} | Public, origin/CSRF | Authenticate, rotate session ID; session rows | 400 validation,401 invalid,429 throttle |
| POST /api/v2/auth/logout | C1AuthResource.logout | 204 empty | Authenticated | Invalidate session; framework session rows | 401/403 |
| POST /api/v2/auth/recover | C1AuthResource.recover | 200 Message (generic) | Public, private recovery | If eligible consume recovery code, change credential/version, revoke sessions | 400 invalid form,429 throttle; generic outcome protects account existence |
| GET /api/v2/csrf | V2DepartmentResource.csrf | 200 direct {token} | Authenticated | Read session CSRF | 401 |
| GET /api/v2/demo/metadata | DemoMetadataResource.get | 200 metadata; candidate adds catalogEnabled=true | Public | Read provenance; no business write | 503 inconsistent provenance cohort |
| GET /api/v2/departments/{id} | V2DepartmentResource.getDepartment | 200 direct DepartmentView | Selected scoped org | SELECT department | 404 foreign/missing |
| POST /api/v2/departments | V2DepartmentResource.createDepartment | 201 direct DepartmentView | OWNER/ADMIN selected | INSERT department | 400 invalid,409 duplicate |
| POST /api/v2/invitations/redeem | C1InvitationResource.redeem | 201 new account or 200 existing; InvitationRedemption | Single-use invitation; public origin/CSRF | Consume invitation; create membership, new account/credential/codes when applicable; session | Invalid/expired/reused invitation, invalid input, throttling |
| GET /api/v2/orgs/{organizationId}/activity | ReportingResource.activity | 200 EventPage | OWNER/ADMIN selected equals path | Read merged audit/movement activity | 400 cursor/limit,403 role |
| POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/approve | InventoryResource.approve | 200 OperationView + ETag | OWNER/CUSTODIAN | UPDATE allocation APPROVED, hold; operation receipt, no physical movement | 409 insufficient stock/state/archive,412/428 version |
| POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/cancel | InventoryResource.cancel | 200 OperationView or AllocationChangeView + ETag | Stock role or assigned LEAD own pending | UPDATE CANCELLED and release applicable hold; operation receipt | 409 state,412/428 version |
| POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/consume | InventoryResource.consume | 200 OperationView + ETag | OWNER/CUSTODIAN | UPDATE allocation CONSUMED and total; INSERT CONSUME movement | 409 wrong type/state/time,412/428 version |
| POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/delete | InventoryResource.deleteProjectAllocation | 200 Message | Project writer; LEAD own request | DELETE never-approved eligible allocation | 409 history,412/428 version |
| POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/issue | InventoryResource.issue | 200 OperationView + ETag | OWNER/CUSTODIAN | UPDATE ISSUED, INSERT ISSUE movement; total unchanged | 409 wrong type/state/time,412/428 version |
| POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/return | InventoryResource.returnAllocation | 200 OperationView + ETag | OWNER/CUSTODIAN | UPDATE RETURNED, INSERT RETURN movement; total unchanged | 409 invalid state/partial settlement,412/428 version |
| GET /api/v2/orgs/{organizationId}/allocations/{allocationId} | InventoryResource.allocationState | 200 AllocationState + ETag | Project reader; LEAD assigned | Read allocation status/quantity/version | 404 hidden |
| GET /api/v2/orgs/{organizationId}/allocations | InventoryResource.allocationPage | 200 AllocationPage | OWNER/CUSTODIAN | Read scoped allocation states | 400 page,403 role |
| POST /api/v2/orgs/{organizationId}/allocations | InventoryResource.createLinkedAllocation | 201 LinkedAllocationView + ETag | Project writer, LEAD assigned | INSERT pending linked allocation, receipt/audit; no stock movement | 400 invalid body,409 ended/archive/eligibility |
| GET /api/v2/orgs/{organizationId}/audit | ReportingResource.audit | 200 EventPage | OWNER/ADMIN selected equals path | Read audit history | 400 cursor/limit,403 role |
| POST /api/v2/orgs/{organizationId}/borrowed-allocations/{allocationId}/revoke-sms-consent | InventoryResource.revokeBorrowerConsent | 200 BorrowedView + ETag | Own linked membership | UPDATE consent/contact envelope and version, receipt | 404 hidden,412/428 version |
| GET /api/v2/orgs/{organizationId}/borrowed-allocations/{allocationId} | InventoryResource.borrowedDetail | 200 BorrowedView + ETag | Own linked membership | Read own allocation, redacted contact | 404 hidden allocation |
| GET /api/v2/orgs/{organizationId}/borrowed-allocations | InventoryResource.borrowedList | 200 page BorrowedView | Own linked membership | Read own allocations only | 400 cursor/limit |
| GET /api/v2/orgs/{organizationId}/borrowers | InventoryResource.borrowerOptions | 200 page BorrowerOption | Project reader | Read eligible active membership/account projections | 404 hidden project |
| POST /api/v2/orgs/{organizationId}/exports | ReportingResource.export | 200 raw CSV or JSON attachment | OWNER/ADMIN selected equals path | Read bounded selected dataset; no business mutation | 400 invalid format/dataset; oversized refused |
| GET /api/v2/orgs/{organizationId}/operations/{operationId} | InventoryResource.operationReceipt | 200 stored receipt JSON / durable operation data | Scoped authorized actor according to operation | Read transient receipt or durable movement; no second operation | 404 unknown/hidden; expired temporary receipt does not prove no commit |
| GET /api/v2/orgs/{organizationId}/projects/{projectId}/allocations | InventoryResource.projectAllocations | 200 page ProjectAllocationView | Project reader, LEAD assigned | Read project allocation/permission projections | 404 hidden project |
| POST /api/v2/orgs/{organizationId}/projects/{projectId}/delete | ProjectWorkResource.deleteProject | 200 Message | Project writer; LEAD assigned | DELETE eligible unused project | 409 dependency,412/428 version |
| POST /api/v2/orgs/{organizationId}/projects/{projectId}/lead-assignment | InventoryResource.assignLead | 200 ProjectAccessView + ETag | OWNER/ADMIN | UPDATE project lead/version, receipt/audit | 400 invalid body,409 eligibility,412/428 version |
| GET /api/v2/orgs/{organizationId}/projects/{projectId}/lead-options | InventoryResource.leadOptions | 200 page BorrowerOption | OWNER/ADMIN | Read eligible active LEAD memberships | 403 role |
| POST /api/v2/orgs/{organizationId}/projects/{projectId}/update | ProjectWorkResource.updateProject | 200 ProjectAccessView + ETag | Project writer; LEAD assigned | UPDATE name/dates/version within history guard | 409 history/date,412/428 version |
| GET /api/v2/orgs/{organizationId}/projects/{projectId} | InventoryResource.projectAccess | 200 ProjectAccessView + ETag | Project reader; LEAD assignment scope | Read project/lead/version | 404 hidden project,403 role |
| GET /api/v2/orgs/{organizationId}/projects | ProjectWorkResource.projects | 200 page ProjectAccessView | Project reader; LEAD assigned | Read scoped projects | 400 page |
| POST /api/v2/orgs/{organizationId}/requirements/{requirementId}/delete | ProjectWorkResource.deleteRequirement | 200 Message | Project writer; LEAD assigned | DELETE unused requirement | 409 dependency,412/428 version |
| POST /api/v2/orgs/{organizationId}/requirements/{requirementId}/update | ProjectWorkResource.updateRequirement | 200 RequirementView + ETag | Project writer; LEAD assigned | UPDATE quantity/version respecting coverage/pending bounds | 409 ended/commitment,412/428 version |
| GET /api/v2/orgs/{organizationId}/requirements/{requirementId} | ProjectWorkResource.requirement | 200 RequirementView + ETag | Project reader; LEAD assigned | Read scoped requirement/coverage/version | 404 hidden |
| GET /api/v2/orgs/{organizationId}/requirements | ProjectWorkResource.requirements | 200 page RequirementView | Project reader; LEAD assigned | Read scoped requirements/coverage | 400 page,404 filter |
| POST /api/v2/orgs/{organizationId}/requirements | ProjectWorkResource.createRequirement | 201 RequirementView + ETag | Project writer; LEAD assigned | INSERT requirement, active resource/open project | 409 PROJECT_ENDED/duplicate/archive |
| POST /api/v2/orgs/{organizationId}/resources/{resourceId}/adjust | InventoryResource.adjust | 200 OperationView + ETag | OWNER/CUSTODIAN | UPDATE total; INSERT ADJUST movement; complete operation receipt | 422 NO_CHANGE;409 RESOURCE_BELOW_COMMITMENTS;412/428 version |
| POST /api/v2/orgs/{organizationId}/resources/{resourceId}/image/delete | InventoryResource.removeResourceImage | 200 ResourceState + ETag | OWNER/CUSTODIAN | Clear BLOB/type and update version | 404 hidden,412/428 version |
| GET /api/v2/orgs/{organizationId}/resources/{resourceId}/movements | InventoryResource.movements | 200 MovementPage | OWNER/CUSTODIAN | SELECT append-only stock movements | 400 page input,404 hidden resource |
| POST /api/v2/orgs/{organizationId}/resources/{resourceId}/receive | InventoryResource.receive | 201 OperationView + ETag | OWNER/CUSTODIAN | UPDATE resource total; INSERT RECEIPT movement; complete operation receipt | 400 invalid;409 RESOURCE_QUANTITY_LIMIT;412/428 version |
| GET /api/v2/orgs/{organizationId}/resources/{resourceId} | InventoryResource.resourceState | 200 ResourceState + ETag | OWNER/CUSTODIAN | Read exact total/availability/version | 404 hidden,500 integrity |
| GET /api/v2/orgs/{organizationId}/resources | InventoryResource.resourcePage | 200 ResourcePage | OWNER/CUSTODIAN | Read resource states and reconciled balances | 400 page,403 role |
| POST /api/v2/orgs/{orgId}/accept-transfer | C1GovernanceResource.acceptTransfer | 200 TransferView + ETag | Designated active recipient | UPDATE transfer and owner/admin roles transactionally | 403 actor,409 state,412/428 version |
| POST /api/v2/orgs/{orgId}/invitations/{invitationId}/revoke | C1GovernanceResource.revokeInvitation | 200 InvitationView + ETag, no token | Authorized grantor role | UPDATE invitation status/version | 404 scope,409 state,412/428 version |
| POST /api/v2/orgs/{orgId}/invitations | C1GovernanceResource.invite | 201 InvitationView + ETag (one-time token private) | OWNER/ADMIN, authorized grant role | INSERT invitation with token hash | 400 invalid role,403 restricted grant |
| POST /api/v2/orgs/{orgId}/members/{memberId}/role | C1GovernanceResource.changeRole | 200 GovernanceMemberView + ETag | OWNER/ADMIN subject to protected roles | UPDATE membership role/version; clear affected lead assignment when required | 403 protected role,409 state,412/428 version |
| POST /api/v2/orgs/{orgId}/members/{memberId}/suspend | C1GovernanceResource.suspend | 200 GovernanceMemberView + ETag | OWNER/ADMIN, no protected owner/self | UPDATE membership status/version; clear affected assignments, session access restricted | 403 role,409 state,412/428 version |
| GET /api/v2/orgs/{orgId}/members | C1GovernanceResource.members | 200 MemberPage | OWNER/ADMIN path scope | SELECT membership/account projections | 403 role |
| POST /api/v2/orgs/{orgId}/transfer-ownership | C1GovernanceResource.startTransfer | 201 TransferView + ETag | Owner to eligible active admin, current password | INSERT pending ownership_transfer | 403 role,409 existing/ineligible transfer |
| POST /api/v2/orgs/{orgId}/transfers/{transferId}/revoke | C1GovernanceResource.revokeTransfer | 200 TransferView + ETag | Originating owner | UPDATE transfer status/version | 403 actor,409 state,412/428 version |
| GET /api/v2/orgs | C1SessionResource.organizations | 200 OrganizationView[] | Authenticated own | Read accessible organizations/memberships | 401 |
| POST /api/v2/session/active-org | C1SessionResource.activeOrganization | 200 SessionView | Active membership of requested org | Session selected-org state | 400 missing input;404 inaccessible |
| GET /api/v2/session | C1SessionResource.session | 200 SessionView | Authenticated own | Read account/memberships and active selection | 401 |
| GET /api/v2/workspace/allocations | WorkspacePageResource.allocations | 200 Page<WorkspaceAllocationView> | OWNER/ADMIN/CUSTODIAN selected | Read scoped allocation and requirement context | 403 role,400 bad filter,404 parent |
| GET /api/v2/workspace/departments | WorkspacePageResource.departments | 200 Page<DepartmentView> | Active selected member | Read scoped departments/search | 400 cursor/limit;404 mismatch |
| GET /api/v2/workspace/overview | WorkspacePageResource.overview | 200 WorkspaceOverview | Selected rich-read role (candidate restricts LEAD/MEMBER) | Read scoped counts, previews, shortage and balances | 403 role,409 no selection |
| GET /api/v2/workspace/projects | WorkspacePageResource.projects | 200 Page<WorkspaceProjectView> | Selected rich-read role | Read scoped projects/department/period | 400 bad filter,404 foreign |
| GET /api/v2/workspace/requirements | WorkspacePageResource.requirements | 200 Page<WorkspaceRequirementView> | Selected rich-read role | Read requirements and coverage | 400 bad filter,404 parent |
| GET /api/v2/workspace/resources | WorkspacePageResource.resources | 200 Page<ResourceView> | Selected rich-read role | Read resource projections and reconciled ledger balances | 403 candidate rich-read refusal,400 filter |
| GET /api/v2/orgs/{organizationId}/catalog/{resourceId} | CpxCatalogResource.detail | 200 ResourceDetail | Selected scoped member; active visible resource | Read descriptive fields and availability/image flag | 404 archived/hidden |
| GET /api/v2/orgs/{organizationId}/catalog/{resourceId}/image | CpxCatalogResource.image | 200 raw PNG/JPEG | Same visibility as detail | Read image bytes | 404 no image/hidden |
| POST /api/v2/orgs/{organizationId}/resources/{resourceId}/image | CpxCatalogResource.uploadImage | 200 ImageStatus + ETag | OWNER/CUSTODIAN | UPDATE resource image/type/version | 400 INVALID_IMAGE;413 IMAGE_TOO_LARGE;409 RESOURCE_ARCHIVED;412/428 version |
| GET /api/v2/orgs/{organizationId}/inbox | CpxRequestResource.inbox | 200 Inbox | Selected active membership, role-limited aggregates | Read pending/issued/overdue/shortage counters as role permits | 404 selection/scope |
| GET /api/v2/orgs/{organizationId}/resources/{resourceId}/reservation-forecast | CpxForecastResource.forecast | 200 Forecast | Stock role, selected workspace, active resource | Read ledger/custody and bounded commitment interval; no reservation | 400 INVALID_FORECAST_RANGE;413 FORECAST_SCOPE_TOO_LARGE;500 integrity |
| GET /api/v2/orgs/{organizationId}/allocations/{allocationId}/settlements | CpxSettlementResource.custody | 200 Summary + ETag | Stock role, scoped reusable allocation | Read issued/returned/damaged/lost/outstanding counters | 409 RESOURCE_TYPE_MISMATCH;404 hidden |
| POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/settlements | CpxSettlementResource.settle | 200 MovementReceipt + ETag on fresh commit; durable replay may omit ETag | Stock role, issued reusable custody | INSERT partial movement; UPDATE allocation/version and total if loss; audit/receipt | 400 VALIDATION_FAILED;409 SETTLEMENT_EXCEEDS_CUSTODY/OPERATION_ID_REUSED;412/428 version |
| POST /api/v2/orgs/{organizationId}/reports/export | CpxReportsResource.export | 200 raw CSV or JSON Document; optional X-Next-Cursor | OWNER/ADMIN selected equals path | Read single-request repeatable-read snapshot; no business writes | 400 INVALID_REPORT_REQUEST;404 project;500 integrity; size refusal |
| POST /api/v2/orgs/{organizationId}/resource-imports/preview | CpxResourceImportResource.preview | 200 Preview (valid may be false) | Stock role; scoped workspace | Read/validate normalized CSV and current departments/names; no business writes | Malformed/oversize input; row errors in Preview |
| POST /api/v2/orgs/{organizationId}/resource-imports | CpxResourceImportResource.commit | 201 Imported (fresh); exact saved replay behavior subject to residual | Stock role; actor-bound operation | Atomic INSERT resource/initial movements as applicable, audit, durable import receipt | 400 CSV_DIGEST_REQUIRED;409 CSV_PREVIEW_CHANGED/OPERATION_ID_REUSED/IDEMPOTENCY_KEY_REUSED |
| GET /api/v2/orgs/{organizationId}/resource-imports/{operationId} | CpxResourceImportResource.receipt | 200 Imported | Originating authorized stock actor | Read durable actor-bound import receipt; no new stock | 404 NOT_FOUND |
| GET /api/v2/orgs/{organizationId}/members/{membershipId}/department | CpxCatalogResource.memberDepartment | 200 DepartmentAffiliation + ETag | OWNER/ADMIN; admin excludes owner/admin targets | Read scoped active member affiliation | 403 protected role,404 inactive/hidden |
| POST /api/v2/orgs/{organizationId}/members/{membershipId}/department | CpxCatalogResource.updateDepartment | 200 DepartmentAffiliation + ETag | Same target authority | UPDATE membership primary_department_id/version, audit/receipt | 400 VALIDATION_FAILED;404 scope;412/428 version |
| GET /api/v2/orgs/{organizationId}/catalog | CpxCatalogResource.catalog | 200 Page<CatalogItem> | Active scoped membership; archived filter stock role | Read resource metadata and categorical availability | 403 archived filter,400 filter/page |
| GET /api/v2/orgs/{organizationId}/my-department | CpxCatalogResource.myDepartment | 200 DepartmentAffiliation + ETag | Own active membership | Read primary department | 404 scope |
| GET /api/v2/orgs/{organizationId}/resources/{resourceId}/metadata | CpxCatalogResource.metadata | 200 ResourceMetadata + ETag | OWNER/CUSTODIAN | Read metadata/version | 403 role,404 hidden |
| POST /api/v2/orgs/{organizationId}/resources/{resourceId}/metadata | CpxCatalogResource.updateMetadata | 200 ResourceMetadata + ETag | OWNER/CUSTODIAN | UPDATE steward/unit/category/location/description/version, audit/receipt | 400 VALIDATION_FAILED,404 scope,412/428 version |
| POST /api/v2/orgs/{organizationId}/resources/{resourceId}/archive | CpxCatalogResource.archive | 200 ResourceMetadata + ETag | OWNER/CUSTODIAN | UPDATE archived_at/version; audit/receipt; no stock movement | 409 INVALID_STATE or RESOURCE_IN_USE;412/428 version |
| POST /api/v2/orgs/{organizationId}/resources/{resourceId}/unarchive | CpxCatalogResource.restore | 200 ResourceMetadata + ETag | OWNER/CUSTODIAN | Clear archived_at, increment version; audit/receipt | 409 INVALID_STATE;412/428 version |
| GET /api/v2/orgs/{organizationId}/requestable-projects | CpxRequestResource.projects | 200 Page<ProjectChoice> | Own explicit entitlement, unended project | Read eligible projects with active requirements | 400 page |
| GET /api/v2/orgs/{organizationId}/requestable-requirements | CpxRequestResource.requirements | 200 Page<RequirementChoice> | Own entitlement to specified project | Read active-resource requirements | 400 VALIDATION_FAILED;404 no grant;409 PROJECT_ENDED |
| GET /api/v2/orgs/{organizationId}/my-requests | CpxRequestResource.ownRequests | 200 Page<SelfRequest> | Own request identity | Read only own linked self-service requests | 400 page |
| GET /api/v2/orgs/{organizationId}/projects/{projectId}/request-membership | CpxRequestResource.entitlement | 200 RequestEntitlement + ETag | Project writer, assigned LEAD scope | Read project_request_member and project version | 400 VALIDATION_FAILED;404 hidden |
| POST /api/v2/orgs/{organizationId}/projects/{projectId}/request-membership | CpxRequestResource.changeEntitlement | 200 RequestEntitlement + ETag | Project writer, assigned LEAD scope | INSERT/DELETE link; increment project version; audit/receipt | 409 ENTITLEMENT_INELIGIBLE/INVALID_STATE;412/428 version |
| POST /api/v2/orgs/{organizationId}/self-requests | CpxRequestResource.create | 201 SelfRequest + ETag | Own explicit entitlement, open project | INSERT linked pending allocation; set self_request_operation_id; audit/receipt | 400 VALIDATION_FAILED;404 no grant;409 PROJECT_ENDED/archive |
| POST /api/v2/orgs/{organizationId}/self-requests/{requestId}/cancel | CpxRequestResource.cancel | 200 SelfRequest + ETag | Own pending self-request, even after grant revoked | UPDATE CANCELLED, cancellation time/reason; audit/receipt | 409 INVALID_STATE;412/428 version |
| GET /api/v2/orgs/{orgId}/invitations | C1GovernanceResource.invitations | 200 InvitationPage (safe metadata only) | OWNER/ADMIN with eligible role filter | SELECT invitation metadata; effective expiry | 400 invalid status,403 role |
| GET /api/v2/orgs/{orgId}/transfers/pending | C1GovernanceResource.pendingTransfer | 200 PendingTransferView{transfer}; ETag only when present | Eligible participant; unrelated active member sees null as tested | SELECT permitted unexpired pending transfer metadata | 404/403 invalid scope; no secret |
 
### Candidate response field reference
- CatalogItem: id,name,type,departmentId,departmentName,category,unit,availability,requestable,archived. ResourceDetail: id,name,type,departmentName,category,unit,availability,imageAvailable. DepartmentAffiliation: membershipId,departmentId,departmentName,version. ResourceMetadata: id,name,departmentId,unit,category,location,description,archived,version. ImageStatus: contentType,size,sha256,version.
- ProjectChoice: id,name,endAt. RequirementChoice: id,resourceName,resourceType,quantity. SelfRequest: id,requirementId,projectId,projectName,resourceName,quantity,status,createdAt,projectEndsAt,version. RequestEntitlement: projectId,membershipId,granted,version. Inbox: ownPendingRequests,pendingApprovals,issuedAllocations,overdueAllocations,shortageRequirements (role-dependent nullable aggregates).
- Forecast: asOf,startAt,endAt,totalQuantity,currentAvailableQuantity,plannedPeakCommitment,conservativeAvailableQuantity,overdueOutstandingQuantity,assumptions,guaranteed (false). Summary: allocationId,issuedQuantity,outstandingQuantity,usableReturnedQuantity,damagedWrittenOffQuantity,lostWrittenOffQuantity,status,version. MovementReceipt: operationId,resourceId,allocationId,kind,quantity,deltaTotal,deltaIssued,occurredAt.
- Preview: formatVersion,normalizedDigest,valid,rowCount,validCount,errors,preview,previewTruncated,errorsTruncated. CsvError: row,column,code. Imported: operationId,createdCount,resourceIds. Preview invalid rows may return 200 with valid=false; never commit such a preview.
- Report request: schemaVersion=1,dataset,format,projectId?,from?,to?,afterId?,limit? (1..1000). UTC from/to must both be supplied and increasing; STOCK_RECONCILIATION rejects date range. Dataset PROJECT_REQUIREMENTS columns id,projectName,resourceName,requiredQuantity,coveredQuantity,shortageQuantity; ALLOCATION_CUSTODY columns id,projectName,resourceName,status,quantity,outstandingQuantity,overdue; STOCK_RECONCILIATION columns id,resourceName,type,totalQuantity,ledgerTotal,holds,outstandingQuantity,availableQuantity. JSON Document: manifest,columns,rows. Manifest: schemaVersion,dataset,filters,asOf,rowCount,firstId,lastId,nextCursor,completeWithinFilter,consistency=SINGLE_REQUEST_SNAPSHOT,demoNotice. Each page is its own snapshot, not a multi-page transaction.

### Identity and existing response families
SessionView: accountId,displayName,activeOrgId,memberships; MemberView: id,organizationId,username,displayName,role,status,version. OrganizationView: id,slug,displayName,role; AccountView: id,username,displayName,status. GovernanceMemberView: id,displayName,role,status,version; MemberPage items,nextCursor. InvitationView id,organizationId,role,status,expiresAt,version,bearerToken (one-time only); InvitationMetadata id,role,status,effectiveStatus,expiresAt,version; InvitationPage items,nextCursor. TransferView id,organizationId,fromMembershipId,toMembershipId,status,expiresAt,acceptedAt,version; PendingTransferView transfer (nullable), with id,fromMembershipId,toMembershipId,status,expiresAt,version. InvitationRedemption organizationId,membershipId,role,newAccount,recoveryCodes,session,csrfToken. Never display secrets from these responses.

ResourceState id,name,type,totalQuantity,availableQuantity,version; AllocationState id,resourceId,status,quantity,version; OperationView operationId,action,resourceId,allocationId,allocationStatus,quantity,totalQuantity,availableQuantity,version; MovementView id,operationId,allocationId,kind,quantity,deltaTotal,deltaIssued,occurredAt; ProjectAccessView id,name,startAt,endAt,leadMembershipId,version; BorrowerOption membershipId,displayName; LinkedAllocationView id,requirementId,borrowerMembershipId,borrowerNameSnapshot,quantity,status,version; BorrowedView id,projectName,resourceName,quantity,status,createdAt,approvedAt,issuedAt,returnedAt,consumedAt,cancelledAt,smsConsent,version; AllocationChangeView id,quantity,status,version; ProjectAllocationView id,requirementId,resourceName,borrowerNameSnapshot,quantity,status,version,canCancel,canDelete; modern RequirementView id,projectId,resourceId,projectName,resourceName,resourceType,quantity,allocatedQuantity,shortageQuantity,version. Pages items,nextCursor. Baseline response aliases reused from the earlier source-bound reference and controller signatures, not newly reverified every DTO field; actual final serialized response takes precedence.

## Appendix D — editorial verification and remaining gates (internal; omit from professor PDF)

Render preflight correction: current InventoryService L201–266 and L1129–1142 show receive/adjust append stock_movement and complete receipts, not a separate audit_event append; adjustment NO_CHANGE is 422 and below commitments 409. InventoryService audit calls are separately visible at L652 and L747. ResourceImageSupport 38e643f2b9e5885296edd81dbb5909741b133b17 L20–21,33–44 establishes image byte/pixel limits and HTTP413 for byte overflow. Fixture L169–224 establishes exact scoped grants; CpxCandidateSchema L20–51 refuses history below V7 (not necessarily exactly V7). No new runtime proof.
Integrated this guide source aecb14b07d91075fdef983ad8f45294ab6603ee5, Report221 source 3414d5b5b16c0164817a89c043c728355eca1ec9; Script223 2e86b8c48fb53d4e8e2e5258050cbc700af2b2c8 remains companion. Reopened exact product controllers: C1AuthResource 26e8558775d2934f96fb15c3500bce854cb5b4cf L40–86; C1SessionResource 75689c04c2bbcd58511c0533abc7ea8f0a25bb41 L41–98; C1InvitationResource 1917b4aa6a7749f46ab53d0136ccc8423781ed6c L41–66; V2DepartmentResource c919d3cfc5d2b9395523fd347d5dd9cc95193d8a L24–37; DemoMetadataResource b39065e38b66a096922a2e2be7c2ac3d8a62b371 full; WorkspacePageResource da4c7b91e92af4f1ae679a3e742047b4175ab18b L26–66; InventoryResource 78ba4be1819c3d1d4c8bf0c1decd7eae10769dee L41–255 selected signatures and receipt L168–181; ProjectWorkResource 17a15b0e69c5a0f8b85ef27d0e9592fbc2581762 L38–95; ReportingResource 30d27fd715ac95b27515e5458ea9cf68b19cacf6 L35–54; C1GovernanceResource 3dcb4a11546b3c4a66e2eac93fc4ca4bce510c29 L38–151; IdentityDtos e597d337d5ee150edcca91390f6411d71f014022 full. Current candidate service records and error/effect ranges: CpxCatalogService 8fedfcc754389a4251cb705fe3e019f9263afa60 L63–76,120–186,209–239,249–294,319–331; CpxRequestService a0ae65098a892e1c8d5438f25941d94dc2f90374 L74–109,151–224,228–282,293–305; CpxSettlementService d94325b688ba10cd110baba8fb1f8133937c98ff L50–114,153–159; CpxForecastService 6def19e61bd6f1cc636a1a9dcc2eb403f756a0df selected 47–125; CpxResourceImportService a9f3f31b4970580a8b0af7c96ca2cd5fc50547d0 selected 59–219; CpxReportsService 51ad65dc6dc288f1c893b5dc2cfb55ba954203f8 L50–92,207–226; C1Service 1db907daa084d0d586a8b65890c0b851cc2b1bc2 L445–590; InventoryService 3b2b6e65cac7f6c22d96e37a86c84137ec121a58 selected guard call sites. All 11 migration column declarations rechecked; prior Report221 dictionary retained within bounded source-derived scope. Node minimum verified package.json 433be4def43abbba0effa56d7682cf493018ed22 L6–8. Source-depth is RELEVANT_RANGES unless full specified. Prior Report200 historical baseline contract 82acfde003751dc03d93dac20481c106d189c7b9 L332–419 and Report220/221 evidence reused, not universal fresh semantic review. 
## New residual: legacy ended-project requirement creation (SOURCE_ONLY / NOT_RUN)
Proposal p5/p8 requires refusal. C1Service.createRequirement L265–275 retrieves scoped project/resource and calls saveNewRequirement L277–282, which only checks catalog active resource then saves; no ended-project guard. ProjectWorkComponent c4a9ec441cbfd9b240292aa204b0d8bb62269309 L98–108 explicitly locks project and refuses PROJECT_ENDED before shared helper. V1 checks end>start but no current time. Source-established missing explicit guard, not actual runtime failure. Directed test same ended fictional project with unused active resource pairs via legacy numeric and UUID endpoints, 409 PROJECT_ENDED and unchanged rows if proposal still governs; future positive, cross-tenant refusal and duplicate. Reconcile prior decisions; smallest shared guard with appropriate project lock/clock if confirmed; no speculative migration. Extra V8 FK deletion constraints: api/C1IntegrityExceptionMapper 667d93a4cdf0a5be50fb719b7268fa04c198d556 L18–24 maps DataIntegrityViolationException to 409; actual department/project dependency refusal pending. Legacy ResourceRepository.sumEffectiveHoldsAndIssuedCustody declaration still sums full issued quantities; no call-site proof in this batch; avoid using it as V11 formula. No failure or new acceptance inferred.


Other unresolved gates: Reports218/219 recovery (CSV department rename, settlement immediate key/ETag, V11 backup/restore), final native debugger/QR/controlled loopback protocol, exact exported archive and local private manuscript reconciliation, hosted access/approval, independent acceptance and actual student recording/submission. No new execution or rendering.
