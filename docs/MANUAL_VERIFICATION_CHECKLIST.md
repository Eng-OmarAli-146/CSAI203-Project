# Manual verification checklist — blank until actually performed

This is a working protocol for the team, not evidence that any step passed. Follow course and institutional rules, obtain appropriate participant consent, and do not put real secrets, personal information or student answers in Git.

## Before any deployment

- Record exact reviewed commit SHA, date, tester, OS, Python, Docker and hardware. Work on an isolated test host and use an isolated database and uploads.
- Generate independent strong production `SECRET_KEY` and `ADMIN_SIGNUP_CODE` privately; do not put values in this document, Git or screenshots. Use HTTPS at a trusted proxy. Never expose `python run.py`: it enables debug and seeds demo accounts.
- Read `deployment/README.md`, `Dockerfile`, `.env.example` and verify that the database and uploads are on a persistent writable volume.

## Container and persistence (not run here)

1. Build the exact reviewed commit using `docker build -t quiz-lms:review .`; record build output and exit status.
2. Run with a private env file and named volume as described in `deployment/README.md`. Confirm that missing/default secrets cause startup to fail. Configure an HTTPS reverse proxy and verify secure session cookies.
3. On isolated synthetic data, register an admin using the private code, create a course and PDF resource, register a student, take and submit a quiz. Record status, result and uploaded PDF identifier without exposing actual secrets.
4. Stop and remove the container **without removing the volume**, start another container with the same volume and verify the course, PDF, attempt, answers and score persist. Record pass/fail and what was observed. Test a backup/restore on separate synthetic data.
5. Test invalid secrets, a stopped or read-only volume, size limit and malformed/non-PDF upload. Record failures and recovery; do not claim success unless observed.

## User study for SRS NFR-04 (not performed)

The SRS criterion is at least 90% of representative participants completing core tasks without assistance. Before testing, agree representative recruitment and sample size with the instructor, arrange informed consent, and choose tasks covering login, course/content navigation, quiz completion and visible result. Give each participant a synthetic account and identical instructions. Do not coach them during the measured task; record whether each participant completed **all agreed core tasks** unaided, time, errors and accessibility observations using anonymous identifiers.

Completion rate = number of participants completing all agreed tasks without assistance / total participants × 100. Record denominator, numerator, date, environment and recruitment limitations. If none participated, the result is **not tested**, not zero participants passed. Do not count the same person or automated agent as several participants.

## SRS performance NFR-01 (not performed under agreed load)

Agree normal load, dataset size, request mix, test host/network and duration with the instructor or team before acceptance testing. Measure end-to-end successful login, active course browse and quiz list latencies from independent clients, with realistic concurrent sessions, CSRF and HTTPS. Document p95 (nearest-rank or another predeclared method), 95% ≤ 2 seconds criterion, request count, failed HTTP responses, CPU/RAM and software versions. The sequential isolated `scripts/benchmark_core.py` probe is not a substitute for this test.

## Review remaining requirements

- Verify all FR-01–FR-20 scenarios, including authorization, result ownership, timeout, hold/resume and existing attempts after question edits. Test concurrent save, finalization and hold on file-backed SQLite; record race outcomes and DB busy errors.
- Validate all SRS NFR acceptance criteria against real evidence. Check all schema tables/fields/constraints against ORM and design. `paused_at` is present in the current schema/model but the rest remains to review.
- Keep original uploaded SRS PDFs unchanged as requested. Resolve any discrepancy through the instructor/team-approved process.
- Confirm team IDs, accounts, contribution records, allowed AI assistance, representative details, historical Phase 4 submission, TA access, current Moodle deadline, oral demonstration and final archive match to main.
