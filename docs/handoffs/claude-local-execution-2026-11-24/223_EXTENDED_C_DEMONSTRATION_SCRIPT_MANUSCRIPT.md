# OrgResource — demonstration script and recording direction
**Student rehearsal manuscript — not recorded or submitted.** Single Extended C product, exact reviewed source d3b5aa746ef6052d63e075a52b80559ccff5386f. Adapt narration into your own words after understanding and rehearsing the software. All outputs marked expected until actually observed. No AI-generated footage or voice represented as a student's demonstration. Guide224 is the companion guide. Old Report200 40-shot two-edition manuscript (9034275ecbd70b90b7f088fc00264746511a40a2, 420 lines) was reopened; its course evidence objectives are retained below, its A-specific commands, methods, deletion and dual-edition claims superseded by Report214. 

## Recording plan and preparation (not spoken)
Capture actual Eclipse, terminal, MySQL client, Postman and browser from the verified exported software. Use 1080p or actual readable resolution, increase editor/SQL/Postman text size before recording. Crop sensitive panels, disable notifications, use consistent cursor highlight and visible HTTP status. No passwords, cookies, raw invite/recovery tokens, real phone numbers, encryption keys, actual personal data, raw BLOBs or private environment/logs. Pause recording during authentication/private configuration; resume with redacted response or visible workspace. Narrate action before execution; pause long enough to read actual result, cut only idle time, preserve understandable continuity. Do not edit footage to conceal failures or fake continuity. All samples fictional. Separate database for rehearsal vs actual recording if needed; don't replay successful mutations just for a retake. Do not reset anything shared.

Prepare approved guarded disposable MySQL8.0 instance, exact verified export, JDK21, Eclipse JavaSE-21, Node/Maven; build frontend then backend. Use actual local setup, as Guide224 §3, with owner-private credentials and independently verified PID, loopback port, server UUID/datadir/schema. Expected candidate profile c1-test,cpx-candidate only for isolated HTTP; SMS disabled except separate controlled loopback protocol fixture. Record exact artifact hashes and fixture IDs privately. Organize tabs with SQL snippets, source, collections. Keep scratch record of organization numeric ID N and public UUID U, department D, project P/Puuid, resource R/Ruuid, requirement Q/Quuid, allocation A/Auuid, current ETag, operation ID and key. Use actual values, not these symbols. Use fresh names suffixed with unique recording tag. Read exact current date/Manila time; projects must have future start at creation, allow enough time to reach active window before issuing/consuming, never change clock. A future date beyond recording duration makes issue impossible. Prepare separate future disposable CRUD chain, main reusable pool, consumable pool, and CPX twelve-unit scenario. Do not mix counts across scenarios.

Use P1=C3-28-Operations, P2=C6a-Reporting, P3=V7-Supplementary, P4=CPX-Candidate (full filenames in Guide224 Appendix A). Named cases are references, not permission to execute full collections on persistent data. Collection scripts may create their own fixtures, change role, disable account or assume prior state; copy relevant request into a private manual workspace, set actual variables/headers/body; only execute when dependencies satisfied. If running ordered suite use a fresh dedicated fixture; the CPX suite's 12-unit stock math is distinct from the guide's optional 10-unit worked example. Postman cookie jar and same numeric origin; refresh CSRF after login and workspace selection. Auth responses and environment values kept off camera. For writes use expected version and fresh cryptographically random operation key where declared. For uncertain outcomes keep same logical identity, inspect GET receipt/state, do not issue fresh-key retry.

### Evidence rules and timing
S01–S27 below are chapter-sized scenes with sub-actions. Suggested speaking time ranges are editorial planning aids, not a required video duration or an estimate of execution time. Rehearse actual actions and decide duration with course requirements; prioritize CLO1–10, initialization, all five runtime domain CRUD and stock workflows, then course-related extensions. Supporting or destructive administrative operations appear in appendix/reference; no need to reset legitimate records or disclose secrets for coverage. For each read show URL/filter, actual HTTP output and safe SQL projection as relevant. For each write capture before rows, request, status/response, after rows and ledger deltas where applicable. For each refusal capture actual status/code and unchanged relevant rows, allowing separately scheduled/session effects only if explained. If a check fails, stop that scene, record actual failure privately, investigate against exact source, rehearse using new owned fixture if needed; never assert success without evidence. 

Use these SQL patterns repeatedly; replace numeric values with actual selected fictional IDs, after SELECT DATABASE() and @@server_uuid identity check. Never show raw secrets. 
```sql
SELECT DATABASE(), @@server_uuid, VERSION(), @@port, @@datadir;
SELECT installed_rank,version,script,checksum,success FROM flyway_schema_history ORDER BY installed_rank;
SELECT TABLE_NAME,ENGINE FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_TYPE='BASE TABLE' ORDER BY TABLE_NAME;
SELECT id,name FROM department WHERE organization_id=101 ORDER BY id;
SELECT id,department_id,name,start_at,end_at FROM project WHERE organization_id=101 ORDER BY id;
SELECT id,name,type,total_quantity FROM resource WHERE organization_id=101 AND id=202;
SELECT id,project_id,resource_id,quantity FROM resource_requirement WHERE organization_id=101;
SELECT id,requirement_id,resource_id,quantity,status FROM allocation WHERE organization_id=101;
SELECT kind,quantity,delta_total,delta_issued FROM stock_movement WHERE organization_id=101 AND resource_id=202 ORDER BY id;
SELECT COALESCE(SUM(delta_total),0) ledger_total,COALESCE(SUM(delta_issued),0) ledger_issued FROM stock_movement WHERE organization_id=101 AND resource_id=202;
```
101/202 are placeholders. For rows you delete use WHERE organization_id=N AND id=actualID before/after, count must change from one to zero. For protected tables show safe counts or explicitly selected role/status/metadata only. Full field names in Guide224 and Report221.

## S01 — Opening and purpose (30–60 seconds)
**Screen:** title then actual portal overview (record title after launch, then place here; no mock screenshots). Show fictional department/project/resource data only.
**Narration:** “OrgResource helps student organizations plan activities and coordinate their equipment and supplies. Departments oversee projects; projects specify resource requirements, and allocations record requests, approvals, issuance, returns and consumption. I will demonstrate how the system connects Java, REST APIs, validation, MySQL, and a web interface.”
**Check:** actual selected fictional workspace and visible integrated app. Do not claim Ateneo deployment, real usage or external SMS. Transition: “First, I will show the exported software and its setup.”
**Observed:** [student completes after recording]

## S02 — Eclipse project and libraries (60–120 seconds)
**Screen:** verified Software folder and fresh Eclipse workspace, actual Import Existing Projects/archive path; expand backend/src/main/java, src/main/resources, src/test/java, Maven Dependencies, sibling frontend/postman. Show JavaSE-21 and actual backend/pom.xml. Highlight Spring Boot, Jersey, JPA, MySQL, validation, Retrofit and Gson; Node build source. 
**Narration:** “The backend uses Java 21 and Maven. Jersey handles REST requests, Spring injects the components, and Hibernate maps Java entities to MySQL. The React frontend is built and included as static assets. The software is exported as one coherent project delivery.”
**Check:** actual archive import, dependencies resolve, no unexplained errors. Show actual Java version; modern Jakarta REST/persistence distinguished from course Javax Validation. If IDE import fails, do not label folder inspection as successful import. Transition to build.
**Observed:** [pending]

## S03 — Build and empty database (60–120 seconds)
**Screen:** show successful actual build command/exit status (frontend npm ci/npm run build; backend mvn clean package, actual available wrapper if applicable). Show generated JAR, no invented package path. MySQL verified loopback owned fixture, SELECT DATABASE(), @@server_uuid, VERSION(), @@port, @@datadir and SHOW TABLES before setup. Show application.properties lines1–25 with placeholder environment names only.
**Narration:** “The database URL and credentials are supplied through process settings. The application uses a new local database and separate migration and runtime permissions. Initially, the schema has no application tables.”
**Check:** owned identity, actual empty schema before any writes; secret-bearing commands excluded. If wrong connection stop. Transition to initialization.
**Observed:** [pending]

## S04 — Real initialization and candidate startup (90–180 seconds)
**Screen:** C1Application lines34–70, C1BootstrapService, V1–V7 migration files, protected bootstrap command from Guide224. Hide printed one-time recovery codes. Show actual V7 tables/history and safe organization/account/membership counts. Stop owned baseline app if running. Show CpxCandidateSchema lines19–51 and V8–V11 filenames, private configuration of CPX_MIGRATION_* and actual --migrate-cpx-candidate invocation, then SELECT migration history and table inventory. Grant new scoped runtime tables as Guide224. Start exact candidate JAR with c1-test,cpx-candidate and ordinary reminders disabled; browser loopback. 
**Narration:** “The application initializes its baseline through Flyway and an explicit offline owner bootstrap. The additional candidate migrations are prepared separately, on this confirmed fictional database. On normal candidate startup, it validates the prepared schema instead of automatically migrating it.”
**Check:** actual V1–V7 then V1–V11 success, expected 18 then 20 tables (source-derived until observed), no failed migration; normal startup and metadata available. Show safe sample row counts and explain later domain data created through APIs. Never use hosted target or manual schema repair. If offline guard refuses, verify identity, stop; do not bypass. Transition to Postman.
**Observed:** [pending]

## S05 — Session, workspace and REST access (45–90 seconds)
**Screen:** Postman P1 AUTH01–05 or P4 001–006; show GET csrf URL, hide value; login privately, GET orgs then POST active-org with actual fictional UUID, refresh token; GET /api/v2/session and /api/v2/demo/metadata. Show 200 and catalogEnabled=true; show authorized portal. If desired GET protected API logged out (401) with separate cookie jar. Include P3 007–009, account own metadata and legacy CSRF alias as reference. Logout only at intentional role switch.
**Narration:** “The application uses an authenticated session and an explicitly selected organization. The REST calls are made with the correct session and CSRF information, so the same operation is scoped to the appropriate organization.”
**Check:** correct org and role; secrets not visible, safe 401/403 demonstration only with fictional accounts. Transition to architecture.
**Observed:** [pending]

## S06 — Jersey, component, validation and actual debugger (90–180 seconds)
**Screen:** C1JerseyConfiguration and ResourceResource lines29–32, @Component/@Path/@Autowired; C1RequestValidator, ApiDtos.CreateResource. In actual exported Eclipse source set breakpoints in ResourceResource.create at executable validate/delegate lines, C1Component.createResource, C1Service.createResource, InventoryService.initializeResource. Verify exact line numbers against final source. Stop other owned Java server, debug C1Application with same verified isolated candidate settings; send authenticated POST /api/resources with name unique, type REUSABLE, totalQuantity 0 (create dedicated debug record). Step through DTO and component/service, reach repository save, resume. Show HTTP201 and scoped row query. 
**Narration:** “Jersey maps the URL and HTTP method to this Java resource. The request validator checks the input, Spring supplies the component, and the service executes business rules and repository operations. The database row is created only after the request is accepted.”
**Check:** real breakpoint suspended at executed line, actual values and request correlation, no credentials, no prolonged transaction pause; resume promptly. If debugger unavailable record actual limitation, no fabricated breakpoint. Use actual record for read/restart, not duplicate create. Transition to JPA.
**Observed:** [pending]

## S07 — Five JPA entities, relationships, repository queries (60–120 seconds)
**Screen:** domain/Department, Project, Resource, ResourceRequirement, Allocation; actual @Entity, @Id, @Column, @ManyToOne and composite join; show Guide224/221 ER model and MySQL information_schema FK rows for selected schema. Open DepartmentRepository scoped derived finder, AllocationRepository.countHistoricallyApprovedByProject JPQL, native ledger projection and StockCustodySql. Show P3 075–080 workspace overview/list filters (actual fixture values).
**Narration:** “A department can manage many projects. Each project may require multiple resources, and a requirement can have multiple allocations. The Java relationships and database foreign keys preserve this structure within the organization. Spring Data supports derived queries, JPQL and native SQL when a ledger calculation needs it.”
**Check:** actual relationships, results matching SQL; distinguish count of records from stock units, 13 JPA classes and 20 expected physical tables, not 20 mapped entities. Transition: “Now I will create the actual business records.”
**Observed:** [pending]

## S08 — Department create, read, edit (35–70 seconds)
**Screen:** P1 D01–03, POST /api/departments {name}, GET list, POST /{id}/update {name}. Record unused disposable D and separate main D. Show DepartmentResource -> C1Component -> C1Service scoped repository. Optional v2 create/read P3 010–011 on separate record.
**Narration:** “A department represents the team responsible for activities. I can create and rename it through the API and immediately see the stored record in MySQL.”
**Check:** expected201/200, actual id, SQL name/name_key/version as applicable. Retain disposable D for reverse deletion; do not use D04 immediately. Transition project.
**Observed:** [pending]

## S09 — Project create, read, edit (40–80 seconds)
**Screen:** P1 P01–03, POST /api/projects {departmentId,name,startAt,endAt}; GET ?departmentId, update name and valid date fields before any approval. Create disposable project plus main projects with future Manila start, end later. Show actual database times and relationship.
**Narration:** “Each project belongs to a department and has a scheduled period. The application checks the department and the date range, and historical approvals can restrict date changes.”
**Check:** expected201/200; project actual ID, correct department, end>start. Ensure enough real time before issue. No P04 until dependent rows removed. Transition resource.
**Observed:** [pending]

## S10 — Resource create, read, update (40–80 seconds)
**Screen:** P1 R01–03 with actual name/type/quantity; create main reusable pool and separate consumable pool, plus zero-stock disposable pool. GET type filter. Update a name or stock before commitments; expectedTotalQuantity equals actual current quantity. Use actual unique disposable IDs and preserve zero stock/no image/no movement for deletion.
**Narration:** “Reusable resources are returned, while consumable resources are used up. The resource record tracks physical stock; changes that affect stock are recorded in the inventory history.”
**Check:** expected201/200, SQL total and INITIAL/ADJUST movements where relevant; for zero stock no INITIAL row. Show stale expectedTotalQuantity refusal P1 R03-STALE only with deliberate distinct intended update and known actual current stock, verify unchanged. Transition requirement.
**Observed:** [pending]

## S11 — Requirement create, read, edit and validation (50–100 seconds)
**Screen:** P1 Q01–03; POST /api/requirements {projectId,resourceId,quantity}; GET project filter, update quantity before allocation; use actual matching scoped IDs. Show Javax Validator and constraints. Send quantity0 with valid parents, then duplicate valid pair, compare rows before/after. Use separate reusable, consumable and disposable chain. 
**Narration:** “A resource requirement links a project to a resource and specifies the quantity needed. Validation rejects invalid quantities, and the service also protects the relationship from duplication.”
**Check:** expected201/200, invalid400 and duplicate409 where actual contract applies; no new row for refusal. Ended-project legacy parity unresolved in Report221; do not claim both paths reject until native test. Transition request.
**Observed:** [pending]

## S12 — Pending allocation and list/filter (40–80 seconds)
**Screen:** P1 A01/A02/A02-STATUS/A02-REQUIREMENT; POST /api/allocations {requirementId,quantity,borrowerName,smsConsent:false}; GET filters. Create one pending disposable allocation for deletion, main reusable request within requirement and stock bounds. Show before/after resource availability and coverage.
**Narration:** “A pending allocation is a request, not an issued item. It can be inspected and filtered, and it does not reserve stock until approved.”
**Check:** expected201 PENDING, reads200, actual total/available unchanged by pending. No real contact. Transition stock.
**Observed:** [pending]

## S13 — Reusable approval, issue, whole return (60–120 seconds)
**Screen:** P1 A03/A04/A05/R05 and history refusal A08-REFUSED; choose main reusable allocation q with only known commitments. GET availability before, approve -> show APPROVED; wait for actual active project, issue -> ISSUED; return -> RETURNED. Show allocation status, movement query and availability each step. P3 060–068 modern versioned equivalents reference or separate fixture, not duplicate transition on same allocation. 
**Narration:** “Approval reserves the requested units. Issuing transfers them to the borrower without changing total physical stock. A usable whole return releases that custody, making the units available again.”
**Check:** with isolated total T and q, no other holds, available T -> T-q -> T-q -> T. ISSUE delta_issued +q, RETURN -q, delta_total zero; approval does not add physical movement. Refused history delete retains rows. Actual states and counts, not invented. Transition stock receipt.
**Observed:** [pending]

## S14 — Versioned receiving, adjustment and receipt recovery (40–80 seconds)
**Screen:** P3 037–042; use separate stock pool (suite uses 10->15->20). GET /resources/{UUID} current ETag; POST /receive {operationId,quantity:5}, If-Match/key; GET /operations/{operationId}; refresh version, POST /adjust {operationId,newTotalQuantity:20}, only when current total=15 and no conflicting commitments; GET movements. Explain InventoryService and immutable ledger.
**Narration:** “Stock can also be received or adjusted independently of allocations. Each versioned operation has an identity, and the system records its effect in the movement ledger.”
**Check:** actual total delta and movement records; use suite expected quantities only if initial stock10, no other changes. If uncertain receipt first, no fresh-key retry. Transition consumables.
**Observed:** [pending]

## S15 — Consumable approval and consumption (40–80 seconds)
**Screen:** P1 A01-CONSUMABLE/A03-CONSUMABLE/A06 or P3 058/069/070; separate consumable pool and requirement. Approve q, show hold; during actual active project consume q. Optional issue refusal for consumable type before consume, if verified. 
**Narration:** “Consumable supplies follow a different lifecycle. Once consumed, they reduce the total stock permanently instead of creating returnable custody.”
**Check:** allocation CONSUMED, total T-q, no issued custody, CONSUME delta_total -q/delta_issued0; actual SQL row and response. Do not repeat consume to retake. Transition cancellation.
**Observed:** [pending]

## S16 — Cancellation, deletion and integrity (60–120 seconds)
**Screen:** P1 A01-CANCEL/A07/A08, Q04 and R04, P04, D04 with actual disposable chain IDs. Never-approved pending allocation cancel then delete; requirement delete; resource delete (zero stock/no image/history); project delete; department delete. Show GET/list and SQL row before/after each. For main history use P1 Q04-REFUSED or P3 073–074 on already-approved/returned allocation; verify unchanged. If approved cancellation demonstration desired use separate request, release hold, retain history.
**Narration:** “The system permits deletion of unused records, while it preserves completed allocation and movement history. I remove the disposable records in dependency order and verify the rows disappear.”
**Check:** each eligible delete200, count1->0; actual refusal409 for protected history; no deletion of real or completed records. Note CPX V8 references may also prevent deletion. Transition images.
**Observed:** [pending]

## S17 — Image upload, persistence, retrieval (60–100 seconds)
**Screen:** P1 IMAGE01–02, or P4 016a and 049b; use actual synthetic tracked PNG; multipart file part, do not force boundary, current version for modern upload. Show ResourceResource.uploadImage or CpxCatalogResource.uploadImage, ResourceImageSupport, Resource image fields. GET raw image, show MIME, save response privately and compare hash with original; SQL OCTET_LENGTH(image_bytes), image_content_type, SHA2(image_bytes,256) scoped resource. Open portal actual preview. Optional P3 044–046 remove image with current ETag and verify GET unavailable; use separate image fixture or defer until QR demo done.
**Narration:** “An image is transferred as multipart HTTP data. The application validates its type and bounds, stores the bytes in MySQL, and returns the actual image through a retrieval endpoint.”
**Check:** successful bytes and hash equal; actual content type and safe headers, no raw BLOB. Invalid image case only on owned fixture; existing bytes unchanged. Resource with image/history cannot be blindly deleted. Transition scheduling.
**Observed:** [pending]

## S18 — Scheduling and controlled Retrofit/Gson (60–150 seconds)
**Screen:** C1Application.WebScheduling lines29–32, C1ReminderScheduler lines59–112, AllocationRepository candidate queries, C3ReminderService/C3ReminderDispatcher, C3ReminderTransport lines32–57, LoopbackRetrofitTwilioClient and TwilioMessagesApi. Show actual fixed delay, 24h due window and claim/dispatch/result separation. If a verified controlled local protocol fixture is available, run its actual test/server from final source and show actual HTTP request form To/From/Body and decoded fictional response, hiding keys/contacts. Ordinary portal remains DISABLED. P1 A09 or P3 065 revocation on dedicated fictional consent case, show consent false and encrypted-contact fields absent via IS NULL booleans; if consent key/fixture unavailable explain source only, do not invent positive reminder.
**Narration:** “Scheduling periodically checks expired allocations and eligible reminders. Retrofit performs an HTTP request and Gson parses the response. This demonstration uses a loopback test service for the Twilio protocol, so no real SMS is sent.”
**Check:** actual test name/command must be confirmed locally; no standalone simulator or runtime delivery claim without receipt. Actual scheduled execution evidence required for full CLO; expiry may be shown on separate valid short-window fixture with actual elapsed time, no clock changes. Instructor acceptance of local provider substitute unconfirmed. Transition modern project work.
**Observed:** [pending]

## S19 — Modern project work, lead assignment and borrower views (60–120 seconds)
**Screen:** P3 028–036,047–056,057–065,062; project UUID GET, versioned update/delete on unused project only, lead options and assigned eligible LEAD, borrower options, requirement list/read/create/update/delete as legitimate, linked allocation request and own borrowed list/detail. Use separate fictional role sessions; hide invitation material. Show ProjectWorkResource/Component and InventoryResource methods.
**Narration:** “The same project and requirement operations also have versioned workspace endpoints. A project lead can work within assigned projects, and a borrower can see their own linked records.”
**Check:** actual roles and UUIDs, returned ETags; if showing stale project version use P3 032 then readback033; no mutation of historical project data. Group related operations in one scene or appendix reference; legacy CRUD already shown. Transition catalog.
**Observed:** [pending]

## S20 — Catalog, department affiliation and archive (60–120 seconds)
**Screen:** P4 007–016, 022–024,033–040,048–051,049a/049b/049c. Use CPX isolated 12-unit loan kit and six-unit requirement. Owner creates stewardship/home departments, sets metadata with operationId/key/version, assigns fictional member to home department; member catalog/search/detail and image, exact stock route refused. Archive unused separate zero-stock resource, GET ordinary catalog excludes it, authorized archived filter includes it, unarchive. Attempt archive unresolved requirement only if intended negative. 
**Narration:** “The catalog provides resource descriptions and departmental stewardship. Members have a scoped catalog view, while stock officers retain the detailed stock controls. Archived resources stay in history but disappear from ordinary selection.”
**Check:** metadata/primary_department_id/archived_at safe queries; expected200, denied403 and unresolved archive409 where named case; no stock changes for metadata/archive. Transition explicit project entitlement.
**Observed:** [pending]

## S21 — Member self-request and inbox (60–120 seconds)
**Screen:** P4 041,050–051,058,065–069a,076–078,085–087. Member initially unentitled, project list restricted; owner grants specific project membership using actual version/key; member creates pending requests quantity1 and4 with distinct operation IDs. My requests/inbox show own rows. Owner confirms pending availability12, approves four-unit request ->8 available. Revoke entitlement; member cancels own pending one-unit request and attempts new request (expected404). Existing approved request retained.
**Narration:** “Department affiliation alone does not authorize a project request. An explicit project entitlement enables member self-service. A pending request does not reserve stock, and removing future entitlement does not erase existing approved commitments.”
**Check:** safe entitlement row count before/after, allocation linked actor/status and durable identity presence (no secret tokens), available12->8. Exact actual roles and session switches. Transition forecast and settlement.
**Observed:** [pending]

## S22 — Advisory forecast and partial settlement (60–120 seconds)
**Screen:** P4 094–101; before issue, forecast valid future interval using actual query values. Show total12,currentAvailable8,plannedPeak4,conservative8,guaranteed=false. Issue four approved reusable units once actual project active. GET settlements and current ETag. POST RETURN_USABLE 2, WRITE_OFF_DAMAGED 1, WRITE_OFF_LOST 1 with new operation IDs/keys and refreshed versions. Show each movement and custody summary, final resource. 
**Narration:** “The forecast estimates availability using known commitments. It is advisory, not a reservation guarantee. Partial settlements record how many units return usable, damaged or lost. Damage and loss reduce both physical stock and outstanding custody.”
**Expected sequence:** assuming no other holds/custody, total12/custody4/available8 -> return2:12/2/10 -> damage1:11/1/10 -> loss1:10/0/10. Final SETTLED_WITH_LOSS; issued4 = usable2 + damaged1 + lost1 + outstanding0. SQL movement deltas (0,-2),(-1,-1),(-1,-1); verify sums. This exact arithmetic comes from P4 assertions; actual observed values required. Immediate replay/key/ETag residual remains; do not stage a blind duplicate mutation for recording.
**Observed:** [pending]

## S23 — CSV import, durable receipt and reporting (60–120 seconds)
**Screen:** P4 103–106,102; select actual fictional CSV fixture (verify header and names in file), preview multipart, display valid/rowCount2 and normalized digest only if safe. Commit same file/digest/op/key; read durable receipt. Show two new resource IDs and safe count/initial movements. Try duplicate preview after commit, no further writes. P2 audit/activity and resource CSV or JSON export; P4 stock reconciliation JSON report manifest and safe rows. Use actual selected organization and allowed role.
**Narration:** “CSV import previews and validates rows before committing them together. The durable receipt identifies the created resources. The reporting operations read scoped data and can export a reconciliation snapshot without changing inventory.”
**Check:** preview no business writes, expected commit201/count2, receipt200 same IDs, actual duplicate detection. GET receipt is recovery path after mutable department rename; no exact POST replay claim under all conditions. Reports are not database backups. Transition governance.
**Observed:** [pending]

## S24 — Governance and permission boundaries (40–90 seconds)
**Screen:** owner members and invitation metadata (P3 081–086, P4 018), invite and redeem on fictional secondary account off camera, show safe role/status, optional revoke unused invitation; P4 117–140 pending transfer discovery visible to participants and absent for unrelated member, then revoke. Do not accept ownership transfer of recording workspace just for coverage; reference P3 acceptance on separate disposable rehearsal. Do not expose tokens, passwords or real account information. 
**Narration:** “Workspace permissions follow the membership role. Invitation and ownership-transfer metadata are available only to authorized participants, and the system restricts changes to protected roles.”
**Check:** actual allowed/refused statuses, safe membership/transfer status rows, no secrets. Role changes and suspension only on throwaway secondary account, not main recorder. Transition account protections.
**Observed:** [pending]

## S25 — Account recovery and protected lifecycle (20–45 seconds; reference)
**Screen:** source and safe account status view. P3 090–099 password change, recovery-code rotation/recovery and disable are protected reference or separate privately rehearsed disposable account; never display raw recovery codes or execute against main owner. Explain session invalidation/expiry and protected tables. 
**Narration:** “Credential and recovery records are managed by the account lifecycle. They are protected rather than exposed as unrestricted CRUD operations. Audit and movement history are retained.”
**Check:** actual demo shown only if privately rehearsed and safe redaction; otherwise label source/reference, not live proof. 
**Observed:** [pending]

## S26 — Integrated portal, QR/link, restart and operational boundaries (45–90 seconds)
**Screen:** actual portal overview and relevant department/project/resource/request/borrowed/inbox/exports views, role-sensitive navigation. Open actual resource link /#/resource/{orgUUID}/{resourceUUID}; if real QR decoding verified locally, scan actual displayed code using authorized device/tool, compare decoded URL and authenticated landing; otherwise show link navigation and disclose QR decode pending. Stop owned debugger/JAR; restart same final packaged JAR on same schema, login and select same org; GET previous records and SQL confirm state. Optional exact GET/HEAD internal health probes only when enabled and verified; not part of 121 Jersey routes. No unsupported backup/restore or hosted demonstration.
**Narration:** “The interface uses the same API and permissions as Postman. A resource link points to an authenticated catalog view, and restarting the application preserves the stored records.”
**Check:** actual restart and persisted IDs, actual link/decoded URL if available. V11 backup/restore and hosted activation remain unqualified; show actual hosted app only after separate authorization and verified target. Transition conclusion.
**Observed:** [pending]

## S27 — Conclusion and submission checks (25–50 seconds)
**Screen:** actual integrated result and safe final SQL/portal summary. 
**Narration:** “The project connects departments, projects, resources, requirements and allocations through a Java REST service with validation, persistence, scheduling and a web interface. The additional workspace and inventory functions support controlled access, traceable stock changes and resource coordination. The external-service demonstration uses a controlled local protocol fixture. The results shown are from the actual local system.”
**Check:** adjust narration to what actually succeeded. Student reviews final guide and actual exported project, confirms instructor access to actual recording, Canvas requirements, truthful certificate and specific acknowledgment of external assistance. No claimed guaranteed grade or production readiness. Owner-reported Canvas Dec4 23:59 PHT; verify authenticated Canvas separately. DOCX personal rehearsal aid, not video replacement. 
**Observed:** [pending]

## Appendix — route-to-scene crosswalk (121 routes, reference and rehearsal)
All routes mapped to a scene, not all asserted executed or required to narrate separately. Core routes are live demonstration targets; related modern equivalents and supporting operations grouped, and protected actions explicitly reference/optional isolated rehearsal. P1–P4 representative named case may assume different fixture dependencies; use Guide224 for request values and full Report220 for every matching name. Exact runtime outputs remain pending. Route order matches Report220, Guide224.
| # | Route | Actual method | Scene | Treatment | Representative request |
|---:|---|---|---|---|---|
| 1 | POST /api/allocations/{id}/approve | AllocationResource.approve | S13 | Core live action | P1: A03 POST approve reusable Allocation |
| 2 | POST /api/allocations/{id}/cancel | AllocationResource.cancel | S16 | Core live action | P1: A07 POST cancel Allocation |
| 3 | POST /api/allocations/{id}/consume | AllocationResource.consume | S15 | Core live action | P1: A06 POST consume consumable Allocation |
| 4 | POST /api/allocations/{id}/delete | AllocationResource.delete | S16 | Core live action | P1: A08-REFUSED POST issued Allocation delete |
| 5 | POST /api/allocations/{id}/issue | AllocationResource.issue | S13 | Core live action | P1: A04 POST issue reusable Allocation |
| 6 | POST /api/allocations/{id}/return | AllocationResource.returnAllocation | S13 | Core live action | P1: A05 POST return reusable Allocation |
| 7 | POST /api/allocations/{id}/revoke-sms-consent | AllocationResource.revokeSmsConsent | S18 | Core live action | P1: A09 POST revoke SMS consent |
| 8 | GET /api/allocations | AllocationResource.list | S12 | Core live action | P1: A02 GET Allocations by status and requirement |
| 9 | POST /api/allocations | AllocationResource.create | S12 | Core live action | P1: A01 POST reusable Allocation |
| 10 | POST /api/departments/{id}/delete | DepartmentResource.delete | S08 | Core live action | P1: D04 POST eligible Department delete |
| 11 | POST /api/departments/{id}/update | DepartmentResource.update | S08 | Core live action | P1: D03 POST Department update |
| 12 | GET /api/departments | DepartmentResource.list | S08 | Core live action | P1: D02 GET Departments |
| 13 | POST /api/departments | DepartmentResource.create | S08 | Core live action | P1: PREP-01 POST workflow Department |
| 14 | POST /api/projects/{id}/delete | ProjectResource.delete | S09 | Core live action | P1: P04 POST eligible Project delete |
| 15 | POST /api/projects/{id}/update | ProjectResource.update | S09 | Core live action | P1: P03 POST Project update |
| 16 | GET /api/projects | ProjectResource.list | S09 | Core live action | P1: P02 GET Projects |
| 17 | POST /api/projects | ProjectResource.create | S09 | Core live action | P1: PREP-02 POST workflow Project |
| 18 | POST /api/requirements/{id}/delete | ResourceRequirementResource.delete | S11 | Core live action | P1: Q04-REFUSED POST referenced Requirement delete |
| 19 | POST /api/requirements/{id}/update | ResourceRequirementResource.update | S11 | Core live action | P1: Q03 POST Requirement update |
| 20 | GET /api/requirements | ResourceRequirementResource.list | S11 | Core live action | P1: Q02 GET Requirements by project |
| 21 | POST /api/requirements | ResourceRequirementResource.create | S11 | Core live action | P1: PREP-04 POST consumable Requirement |
| 22 | GET /api/resources/{id}/availability | ResourceResource.availability | S13 | Core live action | P1: R05 GET Resource availability |
| 23 | POST /api/resources/{id}/delete | ResourceResource.delete | S10 | Core live action | P1: R04-REFUSED POST nonempty Resource delete |
| 24 | GET /api/resources/{id}/image | ResourceResource.getImage | S17 | Core live action | P1: IMAGE-02 GET PNG bytes |
| 25 | POST /api/resources/{id}/image | ResourceResource.uploadImage | S17 | Core live action | P1: IMAGE-01 POST PNG upload |
| 26 | POST /api/resources/{id}/update | ResourceResource.update | S10 | Core live action | P1: R03 POST Resource update |
| 27 | GET /api/resources | ResourceResource.list | S10 | Core live action | P1: R02 GET Resources by type |
| 28 | POST /api/resources | ResourceResource.create | S10 | Core live action | P1: PREP-03 POST consumable Resource |
| 29 | POST /api/v2/account/disable | C1SessionResource.disable | S25 | Protected reference / optional isolated rehearsal | P3: 06 Governance, recovery and account lifecycle / 098 Disable the generated invited account |
| 30 | POST /api/v2/account/password | C1SessionResource.changePassword | S25 | Protected reference / optional isolated rehearsal | P3: 06 Governance, recovery and account lifecycle / 091 Change the fictional account password |
| 31 | POST /api/v2/account/recovery-codes/rotate | C1SessionResource.rotateRecoveryCodes | S25 | Protected reference / optional isolated rehearsal | P3: 06 Governance, recovery and account lifecycle / 090 Rotate the fictional account's one-time recovery codes |
| 32 | GET /api/v2/account | C1SessionResource.account | S05 | Grouped live action or reference, as specified | P3: 01 Session and local fixtures / 008 Read account status |
| 33 | GET /api/v2/auth/csrf | C1AuthResource.csrf | S05 | Grouped live action or reference, as specified | P1: AUTH-01 GET CSRF |
| 34 | POST /api/v2/auth/login | C1AuthResource.login | S05 | Grouped live action or reference, as specified | P1: AUTH-02 POST login |
| 35 | POST /api/v2/auth/logout | C1AuthResource.logout | S05 | Grouped live action or reference, as specified | P3: 02 Project ownership and version checks / 018 Sign out as Owner before invitation redemption |
| 36 | POST /api/v2/auth/recover | C1AuthResource.recover | S25 | Protected reference / optional isolated rehearsal | P3: 06 Governance, recovery and account lifecycle / 095 Recover the fictional sign-in with a rotated one-time code |
| 37 | GET /api/v2/csrf | V2DepartmentResource.csrf | S05 | Grouped live action or reference, as specified | P3: 01 Session and local fixtures / 009 Read the v2 department CSRF token |
| 38 | GET /api/v2/demo/metadata | DemoMetadataResource.get | S05 | Grouped live action or reference, as specified | P3: 01 Session and local fixtures / 001 Inspect the workspace demo classification |
| 39 | GET /api/v2/departments/{id} | V2DepartmentResource.getDepartment | S08 | Grouped live action or reference, as specified | P3: 01 Session and local fixtures / 011 Read the created department via v2 |
| 40 | POST /api/v2/departments | V2DepartmentResource.createDepartment | S08 | Grouped live action or reference, as specified | P3: 01 Session and local fixtures / 010 Create a fictional department via v2 |
| 41 | POST /api/v2/invitations/redeem | C1InvitationResource.redeem | S24 | Grouped live action or reference, as specified | P3: 02 Project ownership and version checks / 020 Redeem Lead invitation |
| 42 | GET /api/v2/orgs/{organizationId}/activity | ReportingResource.activity | S23 | Grouped live action or reference, as specified | P2: C6A-02 bounded activity |
| 43 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/approve | InventoryResource.approve | S13 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 066 Approve the loan allocation |
| 44 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/cancel | InventoryResource.cancel | S16 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 071 Cancel the cancel allocation |
| 45 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/consume | InventoryResource.consume | S15 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 070 Consume the use allocation |
| 46 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/delete | InventoryResource.deleteProjectAllocation | S19 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 072 Delete a canceled allocation that was never approved |
| 47 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/issue | InventoryResource.issue | S13 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 067 Issue the loan allocation |
| 48 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/return | InventoryResource.returnAllocation | S13 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 068 Return the loan allocation |
| 49 | GET /api/v2/orgs/{organizationId}/allocations/{allocationId} | InventoryResource.allocationState | S13 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 061 Read the allocation state and its ETag |
| 50 | GET /api/v2/orgs/{organizationId}/allocations | InventoryResource.allocationPage | S13 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 060 List pending allocations |
| 51 | POST /api/v2/orgs/{organizationId}/allocations | InventoryResource.createLinkedAllocation | S19 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 057 Create pending loan allocation |
| 52 | GET /api/v2/orgs/{organizationId}/audit | ReportingResource.audit | S23 | Grouped live action or reference, as specified | P2: C6A-01 bounded audit |
| 53 | POST /api/v2/orgs/{organizationId}/borrowed-allocations/{allocationId}/revoke-sms-consent | InventoryResource.revokeBorrowerConsent | S19 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 065 Confirm borrowed resource reminder consent is revoked |
| 54 | GET /api/v2/orgs/{organizationId}/borrowed-allocations/{allocationId} | InventoryResource.borrowedDetail | S19 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 064 Read the borrower's detail with no contact fields |
| 55 | GET /api/v2/orgs/{organizationId}/borrowed-allocations | InventoryResource.borrowedList | S19 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 063 List only the signed-in borrower's records |
| 56 | GET /api/v2/orgs/{organizationId}/borrowers | InventoryResource.borrowerOptions | S19 | Grouped live action or reference, as specified | P3: 02 Project ownership and version checks / 036 List active borrower membership options |
| 57 | POST /api/v2/orgs/{organizationId}/exports | ReportingResource.export | S23 | Grouped live action or reference, as specified | P2: C6A-04 CSV resources |
| 58 | GET /api/v2/orgs/{organizationId}/operations/{operationId} | InventoryResource.operationReceipt | S14 | Grouped live action or reference, as specified | P3: 03 Resource versioning, stock and images / 040 Read the authorized receive operation receipt |
| 59 | GET /api/v2/orgs/{organizationId}/projects/{projectId}/allocations | InventoryResource.projectAllocations | S19 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 062 List allocations linked to the specific project |
| 60 | POST /api/v2/orgs/{organizationId}/projects/{projectId}/delete | ProjectWorkResource.deleteProject | S19 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 055 Delete the now-empty project |
| 61 | POST /api/v2/orgs/{organizationId}/projects/{projectId}/lead-assignment | InventoryResource.assignLead | S19 | Grouped live action or reference, as specified | P3: 02 Project ownership and version checks / 035 Assign the eligible LEAD to this project |
| 62 | GET /api/v2/orgs/{organizationId}/projects/{projectId}/lead-options | InventoryResource.leadOptions | S19 | Grouped live action or reference, as specified | P3: 02 Project ownership and version checks / 034 List active LEAD options |
| 63 | POST /api/v2/orgs/{organizationId}/projects/{projectId}/update | ProjectWorkResource.updateProject | S19 | Grouped live action or reference, as specified | P3: 02 Project ownership and version checks / 031 Update the project with its strong If-Match |
| 64 | GET /api/v2/orgs/{organizationId}/projects/{projectId} | InventoryResource.projectAccess | S19 | Grouped live action or reference, as specified | P3: 02 Project ownership and version checks / 029 Read a project and capture its version |
| 65 | GET /api/v2/orgs/{organizationId}/projects | ProjectWorkResource.projects | S19 | Grouped live action or reference, as specified | P3: 02 Project ownership and version checks / 028 List visible versioned projects |
| 66 | POST /api/v2/orgs/{organizationId}/requirements/{requirementId}/delete | ProjectWorkResource.deleteRequirement | S19 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 053 Delete the unreferenced spare requirement |
| 67 | POST /api/v2/orgs/{organizationId}/requirements/{requirementId}/update | ProjectWorkResource.updateRequirement | S19 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 051 Update required reusable quantity |
| 68 | GET /api/v2/orgs/{organizationId}/requirements/{requirementId} | ProjectWorkResource.requirement | S19 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 050 Read a versioned requirement |
| 69 | GET /api/v2/orgs/{organizationId}/requirements | ProjectWorkResource.requirements | S19 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 052 List requirements scoped to the selected project |
| 70 | POST /api/v2/orgs/{organizationId}/requirements | ProjectWorkResource.createRequirement | S19 | Grouped live action or reference, as specified | P3: 04 Requirements and allocation lifecycle / 047 Create reusable requirement |
| 71 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/adjust | InventoryResource.adjust | S14 | Grouped live action or reference, as specified | P3: 03 Resource versioning, stock and images / 041 Adjust reusable stock total from fifteen to twenty |
| 72 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/image/delete | InventoryResource.removeResourceImage | S17 | Grouped live action or reference, as specified | P3: 03 Resource versioning, stock and images / 045 Delete the resource image with its current ETag |
| 73 | GET /api/v2/orgs/{organizationId}/resources/{resourceId}/movements | InventoryResource.movements | S14 | Grouped live action or reference, as specified | P3: 03 Resource versioning, stock and images / 042 Read the movements ledger for the resource |
| 74 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/receive | InventoryResource.receive | S14 | Grouped live action or reference, as specified | P3: 03 Resource versioning, stock and images / 039 Receive five reusable units |
| 75 | GET /api/v2/orgs/{organizationId}/resources/{resourceId} | InventoryResource.resourceState | S14 | Grouped live action or reference, as specified | P3: 03 Resource versioning, stock and images / 038 Read exact reusable state and ETag |
| 76 | GET /api/v2/orgs/{organizationId}/resources | InventoryResource.resourcePage | S14 | Grouped live action or reference, as specified | P3: 03 Resource versioning, stock and images / 037 List inventory resources |
| 77 | POST /api/v2/orgs/{orgId}/accept-transfer | C1GovernanceResource.acceptTransfer | S24 | Protected reference / optional isolated rehearsal | P3: 07 Ownership transfer in the disposable organization / 124 Accept ownership as the designated recipient |
| 78 | POST /api/v2/orgs/{orgId}/invitations/{invitationId}/revoke | C1GovernanceResource.revokeInvitation | S24 | Grouped live action or reference, as specified | P3: 06 Governance, recovery and account lifecycle / 083 Revoke the unused invitation |
| 79 | POST /api/v2/orgs/{orgId}/invitations | C1GovernanceResource.invite | S24 | Grouped live action or reference, as specified | P3: 02 Project ownership and version checks / 017 Issue a fictional LEAD invitation |
| 80 | POST /api/v2/orgs/{orgId}/members/{memberId}/role | C1GovernanceResource.changeRole | S24 | Grouped live action or reference, as specified | P3: 06 Governance, recovery and account lifecycle / 084 Change the fictional LEAD membership to MEMBER |
| 81 | POST /api/v2/orgs/{orgId}/members/{memberId}/suspend | C1GovernanceResource.suspend | S24 | Grouped live action or reference, as specified | P3: 06 Governance, recovery and account lifecycle / 085 Suspend the changed membership |
| 82 | GET /api/v2/orgs/{orgId}/members | C1GovernanceResource.members | S24 | Grouped live action or reference, as specified | P3: 02 Project ownership and version checks / 021 Deny governance directory to LEAD |
| 83 | POST /api/v2/orgs/{orgId}/transfer-ownership | C1GovernanceResource.startTransfer | S24 | Protected reference / optional isolated rehearsal | P3: 07 Ownership transfer in the disposable organization / 115 Start a transfer to the generated ADMIN |
| 84 | POST /api/v2/orgs/{orgId}/transfers/{transferId}/revoke | C1GovernanceResource.revokeTransfer | S24 | Grouped live action or reference, as specified | P3: 07 Ownership transfer in the disposable organization / 116 Revoke the first pending transfer |
| 85 | GET /api/v2/orgs | C1SessionResource.organizations | S05 | Grouped live action or reference, as specified | P1: AUTH-03 GET organizations |
| 86 | POST /api/v2/session/active-org | C1SessionResource.activeOrganization | S05 | Grouped live action or reference, as specified | P1: AUTH-04 POST explicit active organization |
| 87 | GET /api/v2/session | C1SessionResource.session | S05 | Grouped live action or reference, as specified | P3: 01 Session and local fixtures / 007 Read current session |
| 88 | GET /api/v2/workspace/allocations | WorkspacePageResource.allocations | S07 | Grouped live action or reference, as specified | P3: 05 Workspace projections / 080 Page allocations with actual workspace filters |
| 89 | GET /api/v2/workspace/departments | WorkspacePageResource.departments | S07 | Grouped live action or reference, as specified | P3: 05 Workspace projections / 076 Page departments with actual workspace filters |
| 90 | GET /api/v2/workspace/overview | WorkspacePageResource.overview | S07 | Grouped live action or reference, as specified | P3: 05 Workspace projections / 075 Read organization overview |
| 91 | GET /api/v2/workspace/projects | WorkspacePageResource.projects | S07 | Grouped live action or reference, as specified | P3: 05 Workspace projections / 077 Page projects with actual workspace filters |
| 92 | GET /api/v2/workspace/requirements | WorkspacePageResource.requirements | S07 | Grouped live action or reference, as specified | P3: 05 Workspace projections / 079 Page requirements with actual workspace filters |
| 93 | GET /api/v2/workspace/resources | WorkspacePageResource.resources | S07 | Grouped live action or reference, as specified | P3: 05 Workspace projections / 078 Page resources with actual workspace filters |
| 94 | GET /api/v2/orgs/{organizationId}/catalog/{resourceId} | CpxCatalogResource.detail | S20 | Grouped live action or reference, as specified | P4: 04 Member self-service and scoped authorization / 049a Read the authorized resource detail by its public UUID |
| 95 | GET /api/v2/orgs/{organizationId}/catalog/{resourceId}/image | CpxCatalogResource.image | S17 | Grouped live action or reference, as specified | P4: 04 Member self-service and scoped authorization / 049b Read the catalog image as the affiliated member |
| 96 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/image | CpxCatalogResource.uploadImage | S17 | Grouped live action or reference, as specified | P4: 02 Department stewardship and minimized catalogs / 016a Upload the fictional catalog PNG with its current version |
| 97 | GET /api/v2/orgs/{organizationId}/inbox | CpxRequestResource.inbox | S21 | Grouped live action or reference, as specified | P4: 04 Member self-service and scoped authorization / 069a Read the member's personal request inbox |
| 98 | GET /api/v2/orgs/{organizationId}/resources/{resourceId}/reservation-forecast | CpxForecastResource.forecast | S22 | Grouped live action or reference, as specified | P4: 05 Issued custody, date-specific forecast and scoped reports / 094 Forecast availability against the approved commitment |
| 99 | GET /api/v2/orgs/{organizationId}/allocations/{allocationId}/settlements | CpxSettlementResource.custody | S22 | Grouped live action or reference, as specified | P4: 05 Issued custody, date-specific forecast and scoped reports / 096 Read issued and outstanding custody |
| 100 | POST /api/v2/orgs/{organizationId}/allocations/{allocationId}/settlements | CpxSettlementResource.settle | S22 | Grouped live action or reference, as specified | P4: 05 Issued custody, date-specific forecast and scoped reports / 097 Return two usable units |
| 101 | POST /api/v2/orgs/{organizationId}/reports/export | CpxReportsResource.export | S23 | Grouped live action or reference, as specified | P4: 05 Issued custody, date-specific forecast and scoped reports / 102 Download a scoped stock reconciliation JSON report |
| 102 | POST /api/v2/orgs/{organizationId}/resource-imports/preview | CpxResourceImportResource.preview | S23 | Grouped live action or reference, as specified | P4: 06 Atomic CSV onboarding and durable receipt / 103 Preview two validated fictional CSV rows |
| 103 | POST /api/v2/orgs/{organizationId}/resource-imports | CpxResourceImportResource.commit | S23 | Grouped live action or reference, as specified | P4: 06 Atomic CSV onboarding and durable receipt / 104 Commit the exact CSV preview atomically |
| 104 | GET /api/v2/orgs/{organizationId}/resource-imports/{operationId} | CpxResourceImportResource.receipt | S23 | Grouped live action or reference, as specified | P4: 06 Atomic CSV onboarding and durable receipt / 105 Read the durable receipt for the same two resource IDs |
| 105 | GET /api/v2/orgs/{organizationId}/members/{membershipId}/department | CpxCatalogResource.memberDepartment | S20 | Grouped live action or reference, as specified | P4: 02 Department stewardship and minimized catalogs / 033 Read the member's version and unassigned home |
| 106 | POST /api/v2/orgs/{organizationId}/members/{membershipId}/department | CpxCatalogResource.updateDepartment | S20 | Grouped live action or reference, as specified | P4: 02 Department stewardship and minimized catalogs / 034 Assign the member to their home department |
| 107 | GET /api/v2/orgs/{organizationId}/catalog | CpxCatalogResource.catalog | S20 | Grouped live action or reference, as specified | P4: 02 Department stewardship and minimized catalogs / 023 Browse only shared items as an unassigned member |
| 108 | GET /api/v2/orgs/{organizationId}/my-department | CpxCatalogResource.myDepartment | S20 | Grouped live action or reference, as specified | P4: 01 Start the isolated candidate and create course fixtures / 007 Read the owner's department affiliation |
| 109 | GET /api/v2/orgs/{organizationId}/resources/{resourceId}/metadata | CpxCatalogResource.metadata | S20 | Grouped live action or reference, as specified | P4: 02 Department stewardship and minimized catalogs / 015 Read versioned stock-officer metadata |
| 110 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/metadata | CpxCatalogResource.updateMetadata | S20 | Grouped live action or reference, as specified | P4: 02 Department stewardship and minimized catalogs / 016 Set the steward and resource metadata |
| 111 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/archive | CpxCatalogResource.archive | S20 | Grouped live action or reference, as specified | P4: 03 Resource archive and restore / 035 Refuse archive with an unresolved requirement |
| 112 | POST /api/v2/orgs/{organizationId}/resources/{resourceId}/unarchive | CpxCatalogResource.restore | S20 | Grouped live action or reference, as specified | P4: 03 Resource archive and restore / 040 Restore the unused resource |
| 113 | GET /api/v2/orgs/{organizationId}/requestable-projects | CpxRequestResource.projects | S21 | Grouped live action or reference, as specified | P4: 04 Member self-service and scoped authorization / 050 Check affiliation alone grants no project request rights |
| 114 | GET /api/v2/orgs/{organizationId}/requestable-requirements | CpxRequestResource.requirements | S21 | Grouped live action or reference, as specified | P4: 04 Member self-service and scoped authorization / 051 Hide project requirements from an unentitled member |
| 115 | GET /api/v2/orgs/{organizationId}/my-requests | CpxRequestResource.ownRequests | S21 | Grouped live action or reference, as specified | P4: 04 Member self-service and scoped authorization / 069 List only the member's two requests |
| 116 | GET /api/v2/orgs/{organizationId}/projects/{projectId}/request-membership | CpxRequestResource.entitlement | S21 | Grouped live action or reference, as specified | P4: 04 Member self-service and scoped authorization / 041 Read the member's request entitlement and project version |
| 117 | POST /api/v2/orgs/{organizationId}/projects/{projectId}/request-membership | CpxRequestResource.changeEntitlement | S21 | Grouped live action or reference, as specified | P4: 04 Member self-service and scoped authorization / 058 Grant the member access to request against this project |
| 118 | POST /api/v2/orgs/{organizationId}/self-requests | CpxRequestResource.create | S21 | Grouped live action or reference, as specified | P4: 04 Member self-service and scoped authorization / 067 Create the cancel pending self-request |
| 119 | POST /api/v2/orgs/{organizationId}/self-requests/{requestId}/cancel | CpxRequestResource.cancel | S21 | Grouped live action or reference, as specified | P4: 04 Member self-service and scoped authorization / 085 Cancel the member's own pending request after revocation |
| 120 | GET /api/v2/orgs/{orgId}/invitations | C1GovernanceResource.invitations | S24 | Grouped live action or reference, as specified | P4: 02 Department stewardship and minimized catalogs / 018 List invitations by effective status without secrets |
| 121 | GET /api/v2/orgs/{orgId}/transfers/pending | C1GovernanceResource.pendingTransfer | S24 | Grouped live action or reference, as specified | P4: 07 Discover and revoke a fictional pending transfer / 118 Discover the pending transfer as its owner |

## Editor-only continuity
Source inputs: evidence/C8/C8_ROUTE_INVENTORY.json 714df9c03260e0fe35679e14e6685a755e382950; evidence/C8/CPX_ROUTE_ADDITIONS.json e50fae307761fa7b44ff79fda94af69f86a94e4f; postman/OrgResource-Extended-C3-28-Operations.postman_collection.json e6c61a10adbfa54a140c493d97b48b36b6c56e39; postman/OrgResource-Extended-C6a-Reporting.postman_collection.json 0c21fd2a53f1b6a25517a492708bbd0850440b84; postman/OrgResource-Extended-V7-Supplementary.postman_collection.json a2be79713becb6a0cc259bdad10e881087e0649f; postman/OrgResource-Extended-CPX-Candidate.postman_collection.json 1953eaea7dec18eb54f3ba5410c903643de91045. Current integrated Guide224 blob f97a9ef07cca0e49292417e54514d1e251cde620 at eef73b90ec8e7de7d0d4e65d7d1305de695e7572; Report221 3414d5b5b16c0164817a89c043c728355eca1ec9; Report200 old script 9034275ecbd70b90b7f088fc00264746511a40a2. Scheduler ba0579ec6e509f93b9dd7964e84a3d00e1d634f8; transport 2f22f72bb268853abc3ef940b9edc64854fbbe54; ResourceResource 6c1021f5427af3f279e777e84e389d31bda3d66e. Native Report217 is reported scoped evidence, actual footage not observed. 27 scenes cover the old 40-shot objectives in grouped form and later CPX, not a mandated count/duration. Scene map derived from actual inventory class/method and saved requests; references do not imply all semantic outputs verified. Guide224 Appendix B now incorporates the data dictionary and repository reference; Appendix C covers the additional 93 routes with response families, roles, effects and main refusal categories. Deterministic manuscript check: all 121 numbered route/class/method rows match and all 27 scene references resolve. No exhaustive behavioral acceptance. Need actual final export and local manuscript reconciliation, verified actual serialized noncore responses, tested startup wrapper/fixture, final DOCX/PDF layout, exact debugger and QR, protocol fixture test name/command, actual rehearsal/recording. Preserve Report218/219/221 directed residuals. No product edits or runtime execution, no render or student attestation. Remove editor-only continuity from professor-facing artifacts; retain in handoff.
