# OrgResource — demonstration script manuscript

DRAFT — NOT RECORDED, NOT SUBMITTED. Student review and rehearsal required. Course Final A first, Extended C separate. Source: frozen A 7f8c0746da18fd54b47f430ac1435ac36e605d67; C candidate 677e98f01e6d067350c1198790210925b2bb1e6f. Source-derived scene drafts from Reports191,192,194. No screenshots or simulated results. Both extracted editions passed bounded isolated build/runtime smoke; no final distributed package or editable DOCX retained. Rendering and student rehearsal remain pending.

## Opening (student adapts in own words)

"OrgResource is a resource coordination system for student organizations. It connects Departments, Projects, Resources, Requirements and Allocations to help track what a project needs, what is available and what has actually been issued or consumed. I will demonstrate the course implementation first, followed by a separate extension."

## Preflight (not spoken)

Check Canvas and instructor instructions. Use the verified source layout documented in the companion guide: `01 - OrgResource Software/01 - Course Final A` (A) and `01 - OrgResource Software/02 - Extended C` (C). Paths within a scene are relative to its edition root; Eclipse source paths are relative to the imported A backend. Build the sibling frontend and backend before opening the app; generated JARs are not preincluded. C requires explicit offline bootstrap before normal server start; no C operator scripts are included. Confirm actual approved package, Java8/A and Java21/C, separate local MySQL schemas, correct ports8080/8085, fictional fixtures, no actual credentials or personal information visible; reminders DISABLED. Use private setup before recording, and actual screen/voice of student. Do not open internal engineering records or reveal tokens. Read-only SQL verifies selected schema first. Keep the actual IDs in a private scratch record. No direct SQL mutation, shared DB, external SMS or import of private data. If package is unbuilt/unapproved, stop; this manuscript is not a launch authorization.

Main A workshop: actual future Manila start (suggest +2 minutes) and end +2h, cords reusable8, paper consumable20; requirements4 and5; create only missing records. 02d creates reusable requirement; 04b creates consumable requirement. At 05a explicitly read each entity and demonstrate name/quantity updates if needed (restore intended quantities before allocations). At 05c capture APPROVED and ISSUED state separately; 03d is an explanation interleaved with these state checks and 05d, not a fresh allocation. 04e preview eligible delete, actual 05g performs it. If 02e already proves restart, 05h need not restart again. 07f is optional and only after 08a during C. Use actual returned IDs, verify project active before issue/consume, do not change clock. C initial8 + receipt2 =10 only for new unallocated separate resource. No repeated create or physical mutation to retake a scene; use existing record or clean new fixture. Script contains 40 shot blocks, including optional ones, not a mandated duration.

## Screen and spoken sequence

### 1. 02a

**Screen / action:** Folder then Eclipse Package Explorer: select OrgResource, expand src/main/java, src/main/resources, src/test/java, Maven Dependencies; open backend/pom.xml and .project/.classpath.

**Spoken draft:** "This is the exported Java project. The course edition uses Java 8 and keeps the Java source, resources, Maven dependencies and Eclipse metadata together. The React frontend is built separately and bundled into the executable application."

**Check before continuing:** Actual imported project and JavaSE-1.8 container; dependencies resolve, no unexplained errors.

**Observed result:** [complete during rehearsal; not yet observed]

### 2. 02b

**Screen / action:** POM show Spring Boot parent, Jersey, JPA, validation, MySQL, Retrofit/Gson, bundle-react-ui and Hibernate enhancement; open app.SpringBootApp and JerseyConfig.

**Spoken draft:** "Spring Boot starts the application. Jersey registers the REST controllers; Spring injects the components. The database and inter-service libraries are declared in Maven rather than copied manually."

**Check before continuing:** Actual dependency names/versions and annotations; do not claim REST controllers are MVC.

**Observed result:** [complete during rehearsal; not yet observed]

### 3. 02c

**Screen / action:** Show terminal java -version and successful approved build receipt, then launcher with explicit built JAR path (or actual root JAR), hidden password input off recording. Open http://127.0.0.1:8080 and Postman GET /api/departments.

**Spoken draft:** "The application runs locally and connects to our MySQL demonstration database. This request retrieves the Department records as JSON."

**Check before continuing:** Java8, actual startup, 200 JSON array; empty only if new schema. Record actual outcome.

**Observed result:** [complete during rehearsal; not yet observed]

### 4. 02d

**Screen / action:** Create main D01 department, resource, project using actual IDs before debug or use a separate disposable fixture. Stop owned Java, debug app.SpringBootApp in Eclipse using private DB settings and reminders disabled. Set RequirementController.create line30 (validation), RequirementComponent.create line39 (project lock) and50 (save). In Postman send Q01 actual projectId/resourceId and quantity4 for reusable requirement, not duplicate pair.

**Spoken draft:** "The controller accepts the JSON request and calls the injected business component. The component checks the parent records and rules, then uses the repository to save the Requirement."

**Check before continuing:** Actual breakpoint hits, typed DTO, legitimate IDs, component call, repository save. Resume promptly; HTTP201, allocatedQuantity0/shortage4; use read-only SQL to confirm.

**Observed result:** [complete during rehearsal; not yet observed]

### 5. 02e

**Screen / action:** Resume debugger, stop owned debug launch, restart packaged JAR with same schema. GET /api/requirements?projectId=actual ID.

**Spoken draft:** "The project data remains in MySQL when the Java process restarts. The browser and Postman read the same server records."

**Check before continuing:** Same record ID and values; no concurrent server on8080.

**Observed result:** [complete during rehearsal; not yet observed]

### 6. 04a

**Screen / action:** Open JerseyConfig @ApplicationPath("/api") and RequirementController @Component @Path("/requirements") @Produces(JSON), @Autowired RequirementComponent and RequestValidation. Show Postman method, URL, Body raw JSON.

**Spoken draft:** "Jersey maps the request to this controller. Jackson reads the JSON as a typed request. Spring injects the component and validator; the controller handles input and output rather than implementing inventory logic."

**Check before continuing:** Actual source and POST http://127.0.0.1:8080/api/requirements, Content-Type application/json.

**Observed result:** [complete during rehearsal; not yet observed]

### 7. 04b

**Screen / action:** Send Q01 actual main projectId and consumable resourceId, quantity5. Show ApiDtos.CreateRequirement constraints and component.create lines35–52.

**Spoken draft:** "The validated request reaches a transactional component. It checks the parent records, project period and unique Project–Resource pair, then saves the Requirement through Spring Data."

**Check before continuing:** 201 with actual id, projectId/resourceId, quantity5, allocatedQuantity0, shortageQuantity5.

**Observed result:** [complete during rehearsal; not yet observed]

### 8. 04c

**Screen / action:** Q02 GET /api/requirements?projectId=actualID; show returned array, actual requirement row via read-only SQL.

**Spoken draft:** "GET retrieves the records. The JSON is a response view, including calculated coverage and shortage, rather than an exposed entity graph."

**Check before continuing:** Actual both main Requirements if created; correct IDs and quantities, no secret data.

**Observed result:** [complete during rehearsal; not yet observed]

### 9. 04d

**Screen / action:** POST same valid parent IDs with quantity0; open RequestValidation.validate, DTO @NotNull/@Positive/@Min(1)/@Max(1000000); then repeat valid pair quantity5. Compare GET and SQL before/after.

**Spoken draft:** "The Javax Validator rejects invalid fields before the business operation. The valid but duplicate pair reaches a separate business rule and is refused. Neither request creates another row."

**Check before continuing:** 400 VALIDATION_FAILED, generic message One or more request fields are invalid.; 409 DUPLICATE_REQUIREMENT; unchanged persisted rows.

**Observed result:** [complete during rehearsal; not yet observed]

### 10. 04e

**Screen / action:** Open actual Postman reference tree D/P/R/Q/A/IMAGE leaf definitions, show update and delete methods using POST. Show selected Q03 edit5->6->5 before any allocation (two successful saves, verify each) and D05 eligible deletion.

**Spoken draft:** "The collection defines every REST operation. We use GET for retrieval and POST for submissions, including runtime updates and eligible deletes."

**Check before continuing:** 28 unique method/path definitions; do not run reference collection wholesale. Both Q03 edits before allocations, main fixture restored to5.

**Observed result:** [complete during rehearsal; not yet observed]

### 11. 03a

**Screen / action:** Open app/entities Department.java, Project.java, Resource.java, ResourceRequirement.java, Allocation.java. Point at @Entity, @Id, @GeneratedValue, @Column and actual @ManyToOne/@JoinColumn in child entities. Show ERD from Report187, not invented inverse mappings.

**Spoken draft:** "A Department has Projects. A Project needs Resources through ResourceRequirement, and each Allocation belongs to one Requirement. A Resource can be requested by multiple Projects. These relationships are represented by foreign keys."

**Check before continuing:** Actual five entities, four non-null lazy ManyToOne relationships; Requirement unique pair project/resource; 37 mapped fields in guide.

**Observed result:** [complete during rehearsal; not yet observed]

### 12. 03b

**Screen / action:** In MySQL Workbench select new local orgresource; execute SELECT DATABASE() first, stop if mismatch, then scripts/course-a-demo.sql. Show tables, engines, FK query, record counts and joined rows.

**Spoken draft:** "These are the five tables generated from the Java entity mappings. The project and requirement rows refer to their actual parent records."

**Check before continuing:** Actual table names, InnoDB engines and four FKs; actual IDs/counts, no borrower/contact/provider identifiers.

**Observed result:** [complete during rehearsal; not yet observed]

### 13. 05a

**Screen / action:** Departments, Projects, Resource Library, Requirements; create only missing fixture records with actual IDs, rename department/name-only Project or resource using current total, requirement edit before allocations if chosen.

**Spoken draft:** "Departments organize projects, Resources hold physical quantities, and Requirements connect the two. The same server data is visible across the UI and REST requests."

**Check before continuing:** Main department/project, cords8/paper20, requirements4/5, coverage0, shortages4/5.

**Observed result:** [complete during rehearsal; not yet observed]

### 14. 05b

**Screen / action:** Allocations -> Request a resource -> actual reusable Requirement, quantity3, fictional borrower, consent false -> Submit request; filter pending.

**Spoken draft:** "This request records demand, but pending requests do not reserve inventory."

**Check before continuing:** PENDING; cords total8/available8/coverage0/shortage4.

**Observed result:** [complete during rehearsal; not yet observed]

### 15. 03c

**Screen / action:** Open ResourceRequirementRepository.findByProject_Id and AllocationRepository.findByRequirement_IdAndStatus, then Postman GET /api/requirements?projectId=actual project and GET /api/allocations?requirementId=actual requirement&status=PENDING after creating a pending request.

**Spoken draft:** "Spring Data derives a query from the method name. These filters select records belonging to the actual parent ID and, for Allocations, the requested status."

**Check before continuing:** Actual filtered results; before pending exists empty array is valid, do not claim nonempty.

**Observed result:** [complete during rehearsal; not yet observed]

### 16. 05c

**Screen / action:** Approve request -> confirm. Refresh Resource Library/Requirement. Check actual active project before Issue batch -> confirm.

**Spoken draft:** "Approval reserves three units; issuing changes custody, so it does not subtract the stock a second time."

**Check before continuing:** APPROVED T8 A5 C3 S1, ISSUED T8 A5 C3 S1; no issue outside active period.

**Observed result:** [complete during rehearsal; not yet observed]

### 17. 03d

**Screen / action:** Open AllocationRepository.sumEffectiveHolds, sumIssuedCustody, sumCoveredQuantity and ResourceComponent.availableQuantity. After D05 reusable pending/approval/issue/return compare GET availability and RequirementView.

**Spoken draft:** "The JPQL query works on entity properties. Approval creates a hold, issuing moves the batch into custody, and returning restores availability while retaining fulfilled demand."

**Check before continuing:** Actual state sequence 8/5/5/8 available and coverage0/3/3/3; shortage4/1/1/1 with D01 fixture, if verified in rehearsal.

**Observed result:** [complete during rehearsal; not yet observed]

### 18. 05d

**Screen / action:** Record usable return -> confirm; refresh. Postman repeat return and delete actual returned ID only if desired.

**Spoken draft:** "The full usable batch returns to available inventory. The requirement still records fulfilled demand, and historically approved records cannot be deleted."

**Check before continuing:** RETURNED T8 A8 C3 S1; repeat409 INVALID_ALLOCATION_STATE; delete409 HISTORY_PROTECTED. Terminal UI buttons absent, so use Postman for negative.

**Observed result:** [complete during rehearsal; not yet observed]

### 19. 05e

**Screen / action:** Additional reusable allocation1, approve, cancel before end; separate pending1, cancel then delete.

**Spoken draft:** "Cancellation releases a reservation. A never-approved request can be physically removed, while approved history is protected."

**Check before continuing:** Approved T8 A7 C4 S0 -> cancelled T8 A8 C3 S1; historical delete refused; never-approved record absent after delete.

**Observed result:** [complete during rehearsal; not yet observed]

### 20. 05f

**Screen / action:** Consumable Requirement5, Submit request5, approve. Postman issue while APPROVED -> refusal; Consume batch -> Confirm consumption; repeat via Postman.

**Spoken draft:** "Consumables are used up, not returned. The stock deduction occurs exactly once."

**Check before continuing:** PENDING T20 A20 C0 S5; APPROVED T20 A15 C5 S0; CONSUMED T15 A15 C5 S0; invalid type409 and repeated consume409, no extra decrement.

**Observed result:** [complete during rehearsal; not yet observed]

### 21. 03e

**Screen / action:** Show AllocationComponent.consume transaction and resource save then allocation save; compare consumable GET and read-only SQL after consume.

**Spoken draft:** "Consuming a batch reduces physical stock once in the same transaction that records the consumed state. Repeating the action is refused."

**Check before continuing:** Actual total20->15; available15 before and after consume; repeat409; no extra decrement.

**Observed result:** [complete during rehearsal; not yet observed]

### 22. 05g

**Screen / action:** Separate disposable department/project/resource0/requirement1 (no allocation), delete requirement, project, resource, department using UI confirm. Main history dependency refusal via Postman as needed.

**Spoken draft:** "Eligible unused records can be deleted at runtime. Linked or historically approved records are protected by the server."

**Check before continuing:** Own fixture disappears; main data unchanged. Main resource delete dependency check precedes stock guard; don't force disabled UI button.

**Observed result:** [complete during rehearsal; not yet observed]

### 23. 05h

**Screen / action:** Overview/Resource Library/Requirements, read-only SQL and actual restart if not yet shown.

**Spoken draft:** "Availability is calculated separately from fulfilled requirements, and the same records remain after restarting."

**Check before continuing:** Actual main cords8/8 coverage3 shortage1; paper15/15 coverage5 shortage0; same persisted IDs; no fabricated screenshot.

**Observed result:** [complete during rehearsal; not yet observed]

### 24. 06a

**Screen / action:** Open SpringBootApp @EnableScheduling, ExpiryScheduler.scanExpiredAllocations, AllocationRepository.findExpiredCandidateIds and expireIfEligible.

**Spoken draft:** "Spring schedules expiry checks. Unfulfilled pending or approved requests are cancelled when a Project ends. An issued batch remains in custody until it is actually returned."

**Check before continuing:** Actual @Scheduled configuration and predicate; default 1h delay. Show existing executed expiry test output or separately rehearsed controlled fixture, not fabricate elapsed-time result.

**Observed result:** [complete during rehearsal; not yet observed]

### 25. 06b

**Screen / action:** Open ReminderScheduler.scanUpcomingReturns, candidate JPQL and ReminderDispatcher, ReminderComponent.

**Spoken draft:** "A different scheduled task finds issued reusable batches due within 24 hours, with consent. It records a claim, rechecks eligibility, performs the HTTP request, and saves the outcome."

**Check before continuing:** Actual inclusive now/exclusive now+24h, distinct transactions, one-time claim, stale UNKNOWN not automatic resend.

**Observed result:** [complete during rehearsal; not yet observed]

### 26. 06c

**Screen / action:** Open FakeTwilioApi and FakeTwilioTransport: form fields To, MessagingServiceSid, Body; Retrofit Call.execute and Gson parser. Open FakeTwilioTransportTest startLoopbackFake and test method.

**Spoken draft:** "This Retrofit interface sends a form-encoded request to a separate local HTTP test endpoint. Gson reads its JSON response. The local endpoint is a simulator, not a real SMS provider."

**Check before continuing:** Actual loopback JDK HttpServer on ephemeral port, test assertions of method/fields/result and request count. Do not display real credentials.

**Observed result:** [complete during rehearsal; not yet observed]

### 27. 06d

**Screen / action:** With owned application stopped if needed, from A/backend Java8 run .\mvnw.cmd -B -Dtest=FakeTwilioTransportTest,TwilioRestTransportTest test (only pure protocol tests; verify local test prerequisites first). Optional Eclipse Debug As JUnit Test for FakeTwilioTransportTest, breakpoint line63/65; inspect fictional form fields and result only, resume.

**Spoken draft:** "This is a real local HTTP request, with a simulated acceptance response. The official-protocol adapter is also tested against a local server. A provider acceptance response is not confirmation that an SMS was delivered."

**Check before continuing:** Actual fresh run 3+4 tests, expected zero failures, simulated HTTP200, one request; do not narrate as observed until run. Failure: show actual failure and retain prior CI evidence separately.

**Observed result:** [complete during rehearsal; not yet observed]

### 28. 06e

**Screen / action:** Open ReminderLifecycleMySqlTest and show actual CI log for five tests, not run on demo database. Show @MockBean ReminderTransport and Clock.

**Spoken draft:** "The database tests separately verify the reminder claim, eligibility, consent withdrawal, stale recovery and concurrency. These tests replace the external transport; they do not prove a live provider send."

**Check before continuing:** Prior actual 5/5 tests passed; explicitly mocked transport; optional guarded rerun only in disposable MySQL acceptance.

**Observed result:** [complete during rehearsal; not yet observed]

### 29. 06f

**Screen / action:** With actual app safe launcher DISABLED, use separate fictional consented allocation, approved dummy destination only, show redacted GET and POST revoke-sms-consent, then GET.

**Spoken draft:** "The contact is not returned by the API. Withdrawing consent clears the saved contact without changing the allocation's inventory status. No real SMS was sent."

**Check before continuing:** Actual smsConsent=false, contactPresent=false, same lifecycle status and stock; no raw phone or provider SID shown; repeat revoke200 if chosen.

**Observed result:** [complete during rehearsal; not yet observed]

### 30. 07a

**Screen / action:** A Resource Library -> create new synthetic Resource total0, confirm actual ID via GET; Postman GET /api/resources/{id}/image before upload.

**Spoken draft:** "The image is associated with the existing Resource, so it is not a sixth business entity."

**Check before continuing:** Resource exists; no image404.

**Observed result:** [complete during rehearsal; not yet observed]

### 31. 07b

**Screen / action:** Postman IMAGE-01: POST /api/resources/{id}/image, Body form-data file type, select actual PNG path; let Postman set multipart boundary.

**Spoken draft:** "Jersey receives a multipart file. The server validates its size, format and actual decoded contents before storing it."

**Check before continuing:** HTTP200 metadata resourceId/contentType/sizeBytes/sha256; actual values from response.

**Observed result:** [complete during rehearsal; not yet observed]

### 32. 07c

**Screen / action:** Open ResourceController.uploadImage, ResourceImageSupport validation, ResourceComponent.storeImage and Resource.java BLOB mapping; read-only SQL SELECT id,image_content_type,OCTET_LENGTH(image_bytes),SHA2(image_bytes,256) FROM resource WHERE id=actualID.

**Spoken draft:** "The binary content is stored in MySQL with its content type; the normal JSON list does not include the image bytes."

**Check before continuing:** Matching byte length/hash, no private data; 2MiB limit, 16,777,216 pixels, PNG/JPEG only.

**Observed result:** [complete during rehearsal; not yet observed]

### 33. 07d

**Screen / action:** Postman IMAGE-02 GET, show binary image and Content-Type; save actual response locally, compare Get-FileHash -Algorithm SHA256 on fixture and response; inspect list JSON.

**Spoken draft:** "This GET serves the original image bytes with the correct media type. The two hashes verify that the returned file is the same."

**Check before continuing:** HTTP200, exact hash equality, no base64 image in list; actual response required.

**Observed result:** [complete during rehearsal; not yet observed]

### 34. 07e

**Screen / action:** If demonstrating negative, use mismatched media or oversize isolated fixture, inspect actual error then GET existing valid image and hash unchanged; delete own zero-stock resource via POST after successful proof.

**Spoken draft:** "An invalid upload is refused without replacing valid content. This unused demonstration record can be removed safely."

**Check before continuing:** 400 INVALID_IMAGE or413 IMAGE_TOO_LARGE; unchanged stored bytes; eligible delete200.

**Observed result:** [complete during rehearsal; not yet observed]

### 35. 08a

**Screen / action:** Switch to separate C folder, show Java21 POM and Flyway migration files V1–V7; open localhost8085; login privately, select intended organization; reveal only fictional workspace.

**Spoken draft:** "The course implementation is the Java 8 edition. This separate extension adds organization-scoped data, accounts, memberships, role restrictions and database migrations."

**Check before continuing:** Actual separate workspace and role; no visible credentials, codes, cookies or real organization names.

**Observed result:** [complete during rehearsal; not yet observed]

### 36. 08b

**Screen / action:** C Resource Library, create dedicated new reusable Resource total8, open detail; Receive additional units quantity2, Record receipt and confirm. Show actual current resource state and movement history, use operation UUID from result to Recover saved receipt.

**Spoken draft:** "Extended C records physical stock changes as movements. The receipt connects the action to a durable stock fact. The current total is reconciled with movement history."

**Check before continuing:** INITIAL +8 and RECEIPT +2, physical total10/available10 if no allocation, one receipt movement. Actual UUID and state, do not invent.

**Observed result:** [complete during rehearsal; not yet observed]

### 37. 08c

**Screen / action:** Open InventoryResource.receive, InventoryService.receive and balance; show current version/ETag and Idempotency-Key contract in source or redacted request metadata.

**Spoken draft:** "Version checks reject stale changes. Operation identities and idempotency allow safe recovery of an uncertain result, rather than deducting or adding stock twice."

**Check before continuing:** Actual source, existing verified CI evidence separate; do not intentionally interrupt live request or replay with new identity. Optional guarded replay only in test fixture, exact same key/body/precondition.

**Observed result:** [complete during rehearsal; not yet observed]

### 38. 08d

**Screen / action:** Activity and Exports; show actual recorded movements and redacted Resources export if authorized. Project work and My borrowed resources navigate only if matching authorized fictional fixture exists; otherwise show actual role-sensitive navigation and source.

**Spoken draft:** "The extension also supports assigned project work, linked borrowers and organization-scoped activity and exports. The UI only exposes operations appropriate to the current role; the server is authoritative."

**Check before continuing:** Actual selected organization, recorded activity; export CSV or TENANT_JSON only, local and redacted. No claim every role/route tested or production deployment.

**Observed result:** [complete during rehearsal; not yet observed]

### 39. 07f optional C

**Screen / action:** In separately authenticated C owner/custodian workspace, Resource Library -> select actual fictional resource -> Resource image section -> Upload PNG or JPEG (maximum2MiB) -> Upload image; show preview; optional Remove image -> Confirm image removal with current state.

**Spoken draft:** "Extended C adds a user-facing image control and role-sensitive management; the course edition demonstrates the underlying HTTP interface in Postman."

**Check before continuing:** Actual saved preview, removal only if authorized. C UI upload uses compatibility numeric resource ID, removal modern org/public resource ID + If-Match (api/extended.ts line97, ResourcesPage lines212–228); do not claim C exact contract identical to A.

**Observed result:** [complete during rehearsal; not yet observed]

### 40. 08e

**Screen / action:** Return to course edition final record view or title card showing actual A outcome, summarize 5 entities/28 operations and actual demo.

**Spoken draft:** "OrgResource connects projects, resource requirements and allocation lifecycles, with persistence, REST, validation, scheduling and external communication. The Java 8 edition demonstrates the course concepts; the separate extension explores stronger operational controls."

**Check before continuing:** Actual A final state and limitations. Confirm only observed features, no real SMS delivery or independent certification.

**Observed result:** [complete during rehearsal; not yet observed]

## Closing checklist (not spoken)

Verify every actual shot and status; check CLO1–10 and assignment coverage in the companion guide's academic requirements section (historical provenance Report194 D09), all 28 Postman definitions present, five justified entities and runtime create/read/delete. Do not claim actual SMS delivery, standalone simulator availability, full 93-route independent verification or production readiness. If a shot fails, record the failure privately and correct only authorized disposable fixture; never fake a result. If no standalone simulator is available, state the demonstrated loopback protocol and separate mock lifecycle limits; ask instructor if additional evidence needed. Prior CI may corroborate, not replace student demonstration. Confirm actual instructor recording access, submission module, peer review applicability, actual authorship and specific outside assistance acknowledgments. Printed deadline Dec5, 2026, Canvas not verified. No guaranteed grade or fixed video duration.
