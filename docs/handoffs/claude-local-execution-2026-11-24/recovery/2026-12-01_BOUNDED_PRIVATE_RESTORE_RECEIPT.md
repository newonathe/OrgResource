# Owner-operated private Northflank dump — bounded local recovery receipt

Date: 2026-12-01 PHT. Scope: explicitly authorized private local restoration only, no hosted mutation, no independent/off-host acceptance.

## Observed execution
Owner returned complete PowerShell output for runner commit 6bb5ecac120617d4c0060677bb4f6a9c8a1833f6, blob 7249825c3e0fab76859f4637c97f2eb4b86e018a, at recovery/verify_private_northflank_dump.py. Download blob and syntax PASS; backup fingerprint and binary regression PASS; table-case regression PASS; dump markers and version PASS; actual LOWER_CASE_TABLE_NAMES=1, owned loopback identity and restricted global-read refusal PASS, SQL_IMPORT=PASS. RAW_TABLE_SET_MATCH=NO, observed 18 tables, no missing expected tables, zero unexpected, case-normalized exact inventory PASS. Seven successful V1–V7 history entries; 18 CHECK TABLE successes; 30 FK groups checked, zero orphans. Owned server stopped, graceful shutdown and workspace removal PASS. RECOVERY_RESULT=PASS_BOUNDED, exit 0 and wrapper completed. Private aggregate row-count results and exact dump SHA/path remain in owner custody and private conversation; no raw dump or records published. Private snapshot is sparse; do not infer present live data or approved full 96-workspace population. Do not use this private dump in fictional harness. Earlier failed attempts 285–290 remain historical evidence.

Evidence classification: owner-provided execution receipt, not direct ChatGPT process or byte inspection; bounded restore of captured snapshot, not full business invariant/application, independent/off-host or live equality verification. Normal workspace deletion is not secure erasure.

## Source checksum reconciliation (actual deterministic check in ChatGPT connector session)

Exact staging 32a4687bd745bfd37b547867e5a72ae1ea623794 and product 2ea228ab2218d13c58db87e403297fc739f96437. Retrieved full seven SQL sources at both refs via GitHub; matching blobs and text. Recomputed CRC32 over UTF-8 lines after removing initial BOM and CR/LF, cast signed int; known CRC32 test string 123456789 returned 3421780262 unsigned. Reference https://github.com/flyway/flyway/blob/main/flyway-core/src/main/java/org/flywaydb/core/internal/resolver/ChecksumCalculator.java and https://github.com/flyway/flyway/blob/main/documentation/Reference/Commands/Validate.md (upstream main reference, not an executed packaged Flyway validate). All actual reported history checksums match computed values; no edits to protected migration files. Prefix extended/backend/src/main/resources/db/migration/.

| File | Identical blob at both refs | Computed and restored checksum |
|---|---|---:|
| V1__extended_c1_baseline.sql | 22b1e0f589ab05d2b0721e5de39bb29b371a2382 | 487101009 |
| V2__spring_session_jdbc_mysql.sql | 4dd537e2bcfb22898fb144860cb5881afe904790 | 1612800101 |
| V3__atomic_inventory_ledger.sql | 37ce7fffc3a2a5aae6556aec22f5c8f7755b363c | 333923465 |
| V4__c3_contact_images_and_reminders.sql | 56d09c0c7f46a23d0d29f8fd5eb236548e86f29d | -624773265 |
| V5__c4_reminder_dispatch_boundary.sql | ff9f7330de52b7f6aba6f4f21c29382896eeb5a5 | -1988611187 |
| V6__c8_project_leads_and_linked_borrowers.sql | 187e5aeff4481d250db9e45f6f7d7cb685e683d4 | 1805794784 |
| V7__c8_local_demo_provenance.sql | 7072ea7d77a7d8d4f03b790e5516e4f7fd470cb0 | -437190484 |

## Next gate — source-only preparation, not authority to execute

At product SHA above, FULL review of the four candidate migration SQLs (prefix extended/backend/src/main/resources/db/cpx-migration/):
- V8__catalog_and_department_affiliation.sql blob62ac313d9cdb820acd668f3dee28ef4093cc43f6: nullable department affiliation and resource catalog attributes, composite tenant FKs, project_request_member.
- V9__self_request_identity.sql blob7256334a5409fc380113cc2b5fff43cb2f0c99c8: nullable self-request operation UUID, scoped unique/index.
- V10__durable_resource_import.sql blob6433963f56e6830f42fe251bcde81bf99109ff29: cpx_resource_import with membership FK and count/format/JSON checks.
- V11__repeatable_stock_settlements.sql blobd17a516535ffdc9d565a5d69aa58dbddffcd6d24: changes stock_movement singleton uniqueness and movement/delta checks, adds allocation settled-with-loss status. MySQL DDL implicit commit risk; do not assume transaction rollback of schema changes.
- application-cpx-candidate.properties blob83a3f6c7f8043a9f69a7a3692079030179e32504 enables both migration locations.
- CpxCandidateSchema.java blobb9a6d61fcb60ba629d37558e2c203a9b50ce66bc FULL: candidate startup validates and refuses pending/V7, CLI requires confirmed fictional loopback schema, exact UUID and MySQL8.0. Do not bypass, repurpose or mislabel real private data.

Next decision: owner may authorize preparation and execution of a separately guarded private **local clone** upgrade rehearsal using the exact V8–V11 resources and an independently reviewed migration mechanism with explicit private-restore authority, not the existing fictional CLI. Before implementation inspect relevant DDL dependencies, exact Flyway/JAR identity and scope, use read-only preflight and private backup fingerprint; no new source migrations, no repair/clean, no shared/hosted endpoint, no application bootstrap, no real SMS. Verify 11 successful history entries and exact 20 tables, original durable row/identity/grant preservation, tenant and inventory invariants, checksums, FK and data consistency, new table-specific rights, clean restart/cleanup. A sparse backup cannot prove all business flows; reuse bounded fictional native Report239/240 evidence. If failure stop and discard owned clone only, preserve original dump. Actual private clone migration NOT_RUN and authorization pending. Hosted migration design, fresh pre-cutover backup/freeze, independent off-host restore, explicit target identity and authorization, memory/resource qualification, credential clearance, rollback including incompatible schema/app, hosted acceptance and academic artifact gates remain open. No deployment required for local academic deliverable unless verified assignment/Canvas says so.
