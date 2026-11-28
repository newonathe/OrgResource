# 185 — Combined terminal CI receipt and Course A repository catalogue
2026-11-29 PHT. Parent 08dfd15778640c5619a3fbc2d171fb6a2bc0e0ff. Goal: consume exact pending CI, check candidate drift, resolve only observed defects and independently complete G05 by actual source. No application, migration, harness or workflow modifications; no new CI. Inline self-review, not independent. Prior Report183 source/conflict review and Report184 receipts retained.

## Integration I08–I10
Live PR61 open draft, not merged, base main96741bbd295a2d1e7b4bbf6a75cb558a793b09bd, head 677e98f01e6d067350c1198790210925b2bb1e6f. Actual compare exact base/head: ahead17, behind0, nine paths, +1893/-90. Changes: verify.yml +157/-0, docs/EXTENDED_C_RELEASE.md +13/-3, C1IdentityAcceptanceTest.java +502/-0, package-extended-c.ps1 +212/-13, test-extended-c-release-inventory.ps1 +668/-0, verify-extended-c-recovery.ps1 +23/-17, verify-extended-c1.ps1 +138/-32, verify-extended-c6a-operator.ps1 +81/-25, verify-extended-package-integrity.ps1 +99/-0. Same scope as Report183, no production/ A/migration paths. No new protected-source delta. Report183's semantic review reused, not re-performed; current exact compare confirms scope. All four jobs terminal success on run46176848139. Prior transient log BlobNotFound during running job resolved on terminal fetch, not a failed test.
C job141077374230 actual 2020-line log: checkout exact lines118,192–222; React 38/3 files lines435–436; identity84 line904, Maven109/0 failure/error/skip line908, BUILD SUCCESS919. Java21.0.13.1 line1255; isolated MySQL8.0.46 lines1956–1991 and loopback Flyway lines793 onward. Seven migrations validated repeatedly (e.g.1190,1241,1270). Newman48+12 requests lines1793/1874, 90+20 assertions lines1799/1880, zero failed. Browser19 passed line1915. Actual terminal step success incl stop containers, job metadata. Hash mismatch line987 is expected refusal within successful small-profile replay, not a bypassed failed test.
Actual bounded additional markers: encrypted cross-server restore 8 fictional orgs/960 allocations,18 tables, separate server/no network, byte row equality and archive cleanup lines1187–1188; original 15 tables unchanged/postflight 3013 events1191–1194; actual process guard, lost response/restart/idempotency 1195–1203; C5 restore non-session row equality and sessions empty1204; old cookie retired, owner selection, changed payload refusal, no stock duplicate, scoped denials, mixed metadata refusal1205–1213; performance 450 measured/75 warmups on same JVM and public fixture1230, JAR 72486427 bytes SHA256 76e5977499edb6a01a0c6de95ce166c2975d08f70bcdbd57680049d1af32c10a line1231 (Linux artifact only); actual browser metadata503 fail-closed1232, recovered application1233; reminder restart distinct JVM, stale claims/dispatch unknown, fresh preserved, other rows equal, no transport1234–1238, cleanup1239; additive 8 workspaces/960 allocations/3013 synthetic events and repeat refused1246; separate partial restore 3 fictional workspaces and refusal1281. No private positive/native/off-host equivalence.
I08 VERIFIED_BOUNDED together with prior Report184 A61 Maven/160 Newman assertions/15 React/1 browser and guard job; I09 VERIFIED_BOUNDED no observed failure requiring correction, exact delta compared and earlier semantic review retained; I10 VERIFIED_BOUNDED integration test/packaging candidate pin 677e98f01e6d067350c1198790210925b2bb1e6f, not approval to merge/release. PR58 4545fdd81a09772f1ac667af9a0f0c034b9e31ee directed identity/outage checks and PR59 c868c90320539d29963f8ee063c7eaa9d9562a07 guard changes represented, PR60 5e013a87386d151e215ac131a14652c465aa05c2 reference-only equivalent migration guard per Report183. Old receipts remain distinct. No unnecessary rerun. Exact candidate used for guide/package planning, frozen A separate. Canonical 33 states unchanged; no authority expansion.

## G05 — complete Course A custom repository declaration catalogue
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
JPQL SUM/MAX may be null with no matching rows; do not describe repository itself as returning zero. COUNT returns count. Parameterized enum lists are caller-defined, do not hardcode undocumented sets in guide. Pageable bounds ID scan, not UI pagination proof. Guide demonstration: show derived nested finder and actual JPQL hold/custody query, then Postman approve/issue/return and inspect state/availability; G07 verifies precise caller arithmetic. G05 VERIFIED_BOUNDED for full declarations and predicates. No source change or separate test execution.

## Next
Report185: I08/I09/I10 and G05 VERIFIED_BOUNDED (16/69 completed, 53 open). PR61 exact combined pin 677e98f0, Verify46176848139 all four actual jobs success; prior Report184 A/React/guard receipts retained, C109 Maven/84 identity, 38 React, 110 Newman assertions,19 browser; fictional recovery/restart/cleanup receipts. No new fix or CI necessary. Next A05 original proposal/current model and operations, A04 exact C feature classification, G02 setup, then A07/S02/G03 and dependencies. G08/G09 wait for their listed prerequisites. No merge/deploy/release/distribution, no local/native/private/independent/student acceptance, L06 HOLD/no WSL, frozen A/V1–V7/P0 unchanged.
