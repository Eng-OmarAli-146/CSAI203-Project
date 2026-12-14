# CSAI203 mandatory-core compliance — working review

This is not a final certification, a Moodle submission, or evidence that course AI rules have been satisfied. Official authority: supplied `CSAI203_Course Project_2026.docx.pdf`. Inspected state: branch `arena/33f86067-csai203-project` at `a015122` plus review files prepared afterward. The actual main merge commit `62b5edd` had a successful Actions run. The owner instructed that uploaded SRS PDFs must not be edited; observations below do not authorize changing them.

Status: **Present** = specified artifact/count found, not overall acceptance; **Partial** = some evidence but missing elements or verification; **Missing** = not found in inspected files; **Unverified** = requires external record, people, access or actual deployment. New work must not be attributed to a team member without their actual participation.

## Phase 1 and common rules

| Requirement | Status | Evidence / remaining action |
|---|---|---|
| Four-person team, topic and repository | Partial | Owner names Omar Ali, Omar Abdo, Karen, Shaimaa; topic/repository exist. Full IDs, team number, representative contact, prior-course eligibility, TA access and historical form submission unverified. |
| Named cover and naming conventions for all deliverables | Partial | Existing PDFs have missing/uncertain IDs and names do not follow official naming convention. Confirm actual submitted versions and official identifiers. |
| Git activity, member branches and contribution fairness | Partial | Prior team branches and merged PRs retained; see `docs/TEAM_RESPONSIBILITY_EVIDENCE.md`. Earlier AI-assisted changes were uploaded through the owner's account; upload identity is not proof of personal authorship. Fairness, accepted responsibilities, Git history and deadline adherence require member/TA review. |
| Folder structure: docs, src, tests, deployment; README | Partial | `docs/`, `tests/`, `deployment/` exist in this working snapshot; code is under `app/`, no `src/`. README has setup, but team names and links to all official docs should be confirmed. Reorganization should not break imports. |
| Academic integrity, oral defense and live demonstration | Unverified | Team must consult instructor re permitted assistance and demonstrate understanding; no AI-generated material should be copied directly into deliverables contrary to S pp.13–14. |

## Phase 2 SRS — do not modify uploaded files

| Requirement | Status | Evidence / remaining action |
|---|---|---|
| 20 FRs and five testable NFRs | Partial | Consolidated SRS pp.9–11 and 16 lists FR-01–20 and NFR-01–05. Detail and acceptance of all scenarios still require review. |
| Three use case diagrams with relationships, IEEE description for each | Partial | Consolidated SRS pp.12–14 has three figures and three broad descriptions, not a distinct description for each displayed case; include/extend and multiplicity do not appear in reviewed figures. Owner prohibits modifying uploaded SRS. Confirm with team/instructor how to address without changing originals. |
| Conceptual classes, description, dictionary, glossary, external interfaces | Partial | Content exists in original documents; case-by-case review and formal acceptance remain. `Phase 2.pdf` includes an inconsistent Authenticate User label/flow and FastAPI references. Preserve original files as instructed. |
| 12–17 pages, covers, font and spacing | Unverified | `Phase 2.pdf` is 16 pages; the 40-page combined document includes design. Official submitted revision, required cover, font and spacing are not established. |

## Phase 3 design

| Requirement | Status | Evidence / remaining action |
|---|---|---|
| Architecture and MVC explanation | Partial | `CSAI203_Phase3_Design_Document_Flask.pdf` pp.5–7; confirm against current source and mandatory diagram detail. |
| Detailed MVC class diagram | Missing | Design p.8 Figure 3 is a domain/model class diagram, not a detailed diagram including controller, service, repository and view interactions. Team must create and verify a current diagram and required class attributes/methods/relationships. |
| Six sequence diagrams and five wireframes | Partial | Design pp.9–14 contains six sequences and six wireframes; required description templates, current method names and UI accuracy need review. |
| ERD, schema and data dictionary | Partial | Design pp.15–18; `database/schema.sql`, `app/models/`. `paused_at` appears in schema/model; full table/constraint/design comparison remains. |
| 12–20 pages and official cover | Partial | Design has 18 pages; exact cover, IDs, font/spacing and officially submitted copy need confirmation. |

## Phase 4

| Requirement | Status | Evidence / remaining action |
|---|---|---|
| At least 10 working FRs with MVC | Partial | `docs/PHASE4_TRACEABILITY_REVIEW.md` maps all 20 to source and tests; historical Phase 4 delivered feature list and independent acceptance are unverified. |
| Implementation and traceability report | Partial | Working review exists; not an official team-authored phase submission. Need dated implemented/deferred state and verified demo at historical cutoff. |
| Archive matching main at Phase 4 submission | Unverified | Past Moodle archive and submission timestamps are not available. |

## Phase 5

| Requirement | Status | Evidence / remaining action |
|---|---|---|
| Full 20-FR implementation, working system and MVC | Partial | Source and tests exist; complete scenario acceptance, all concurrent workflows and deployment behavior not established. |
| At least 12 unit tests and fixtures | Present | `tests/`, `tests/conftest.py`, local 185 passed on working snapshot. The last three tests were added after that merge and were uncommitted when this review was written. |
| Verification of all five NFRs | Partial | `docs/NFR_EVIDENCE_REVIEW.md`, `docs/evidence/local_latency.json`, `tests/test_core_nfr_evidence.py`: focused security/integrity/persistence evidence and synthetic latency, but no representative load, representative usability study or full security/integrity acceptance. |
| Dockerfile and image build | Partial | `Dockerfile`; GitHub Actions main run 49405887931 succeeded in building image. Real container startup, restart, persistence and HTTPS are unverified because Docker runtime is unavailable locally. |
| GitHub Actions on push and PR for tests and Docker build | Present | `.github/workflows/core-checks.yml`; run 49405887931 passed on `62b5edd`. It does not validate files added after that run. |
| Schemas, seed data and safe configuration template | Partial | `database/schema.sql`, `seed.py`, `app/seeds/`, `.env.example`. Compare all DB fields, production provisioning and backups. Development runner seeds demo accounts and enables debug; not a production entry point. |
| Final report 5–8 pages with NFR evidence, user and technical docs | Missing | No accepted final report is present. Team must produce a genuinely team-authored report under course rules using verified results and official IDs. README and deployment notes are not the standalone report. |
| Final ZIP matches exact main at submission, contains all required artifacts | Unverified | No final approved package and Moodle submission. The review snapshot was built before these review changes were merged; the official archive must be checked against main at submission time. Do not call a snapshot final or claim upload. |
| User documentation and deployment | Partial | `README.md`, `deployment/README.md`; production URL, HTTPS, end-to-end demonstration, restore instructions and a real container run remain unverified. |

## Unresolved implementation and verification risks

- Timeout finalization occurs on subsequent requests; hold can pause indefinitely; reconcile timing/grace behavior with the team's SRS and assessment rules. Existing behavior is deliberately not silently redefined.
- Local SQLite write-lock regressions exercise pairs of competing starts, edits, deletes and availability changes; concurrent save/finalize/hold, lock timeouts, scale and other DB engines need targeted verification.
- Attempted question edits are now blocked but preexisting data inconsistencies are not repaired automatically. Record any actual failures before claiming data corruption or a fix.
- PDF file system and DB writes are not a single atomic transaction. Confirm behavior for disk failures, abrupt process exit and backup/restore.
- Production requires non-default secrets; configure strong unique values privately, HTTPS and persistent writable storage. Never ship real credentials or expose the development runner.
- Supplemental user study, real Docker execution, historical submissions and contribution attribution need real people or external evidence. Do not infer success from a script or fabricate it.

## Priority order

1. Team confirms identities, responsibilities and allowed assistance; preserve SRS originals and historical Git records.
2. Run tests on exact reviewed submission commit and complete FR scenario/ownership/timeout review.
3. Run container and persistence tests on a Docker host with safe temporary secrets; review HTTPS and production settings.
4. Perform NFR workload and representative-user studies against the specified criteria, recording actual environment and failures.
5. Team completes design, historical Phase 4 report, 5–8 page final report, accepted workload appendix and official covers/names.
6. Integrate approved changes using the agreed workflow; create, inspect and test final ZIP from exact main state; submit Phase 5 according to Moodle instructions. Bonus remains excluded.
