# 221 — Extended C entity, physical table, repository and lifecycle reference
2026-11-30 PHT. Product d3b5aa746ef6052d63e075a52b80559ccff5386f; handoff intake 6b77c1afd592dcfd85272c1b0dbb67634b701c66; Reports214/217/218/219/220 govern. Original course authority from actual attachment inspection in Report220. This batch reads actual successor Java and migration source. Source-only guide manuscript/reference; no native runtime, independent review, instructor acceptance or actual recording. No product edits, host/private mutation or submission.

## Physical schema and Java entities
Expected 20 physical tables from 19 explicit CREATE TABLE statements in V1–V11 plus Flyway-managed history. 13 JPA classes inspected: 5 domain + 8 identity/governance; 6 further application/framework tables and Flyway history. V8/V10 each add one table; preserve Report219 V7 recovery boundary. This is a source-derived schema, not an actual SHOW TABLES. JDBC-owned fields/table rows are not additional JPA classes.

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

Review depth: core selected field/annotation ranges from Report220; eight identity entity field/annotation ranges directly reopened this turn. Physical V1–V7 DDL all read this turn, V8–V11 full exact source read Report219. No full per-field input DTO equivalence or actual database DDL claim. API DTO validation additionally constrains names, quantities, future project creation, consent and IDs; use Report220 actual DTO map.

## Legitimate lifecycle and course demonstration
Five original domain entities retain runtime CRUD via Report220's exact 28 core routes. C1Service 1db907daa084d0d586a8b65890c0b851cc2b1bc2 L68–200,265–384: department create/list/rename/delete unused; project create/list/update/delete unused, dates locked after historic approval; requirement create/list/update/delete unused, update requires unended project, quantity at least coverage and largest pending allocation. InventoryService 3b2b6e65cac7f6c22d96e37a86c84137ec121a58 L104–194,316–332: positive initial stock generates movement; update checks expectedTotalQuantity and commitments; resource delete active, zero stock, no image/requirement/history; allocation delete only never-approved PENDING/CANCELLED. Image and archive retain appropriate lifecycle, not arbitrary history deletion.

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

## New residual: legacy ended-project requirement creation (SOURCE_ONLY / NOT_RUN)
Proposal p5/p8 requires refusal. C1Service.createRequirement L265–275 retrieves scoped project/resource and calls saveNewRequirement L277–282, which only checks catalog active resource then saves; no ended-project guard. ProjectWorkComponent c4a9ec441cbfd9b240292aa204b0d8bb62269309 L98–108 explicitly locks project and refuses PROJECT_ENDED before shared helper. V1 checks end>start but no current time. Source-established missing explicit guard, not actual runtime failure. Directed test same ended fictional project with unused active resource pairs via legacy numeric and UUID endpoints, 409 PROJECT_ENDED and unchanged rows if proposal still governs; future positive, cross-tenant refusal and duplicate. Reconcile prior decisions; smallest shared guard with appropriate project lock/clock if confirmed; no speculative migration. Extra V8 FK deletion constraints: api/C1IntegrityExceptionMapper 667d93a4cdf0a5be50fb719b7268fa04c198d556 L18–24 maps DataIntegrityViolationException to 409; actual department/project dependency refusal pending. Legacy ResourceRepository.sumEffectiveHoldsAndIssuedCustody declaration still sums full issued quantities; no call-site proof in this batch; avoid using it as V11 formula. No failure or new acceptance inferred.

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

## Next
ACD214-02 source mapping advanced, not closed: use Report220 and Report221 to reconcile existing guide/script manuscripts (Report200/211/217) and complete per-operation I/O/error/SQL effects and component steps. Avoid rereading all repositories absent drift. Codex native directed legacy requirement parity, Report218 residuals, QR/export/runtime/debugger, V11 recovery and separately authorized hosting. Student recording/submission and truthful acknowledgment. No merge/deployment/release.
