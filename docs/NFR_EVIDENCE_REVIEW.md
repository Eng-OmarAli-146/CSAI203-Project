# NFR testing evidence — working review

**Later evidence update:** See `docs/NFR_EVIDENCE_UPDATE.md` and `docs/USER_MANUAL_TEST_EVIDENCE.md` for the representative's subsequent Windows, Docker, participant-feedback and manual-test observations. Statements below describing earlier missing evidence reflect the state when this review was written, not necessarily the latest state.

This report is evidence for team review, not a claim of final SRS acceptance. The numerical criteria below are taken from the existing consolidated SRS p.16, which the owner instructed us not to edit. Run conditions, representativeness and all results require team/instructor review.

| NFR | SRS criterion / method | Actual evidence | Status |
|---|---|---|---|
| 01 Performance | At least 95% of common requests within 2 seconds under agreed normal load. Measure login, course browsing and quiz lists with load/hardware documented. | `scripts/benchmark_core.py` produced `docs/evidence/local_latency.json`: 30 sequential samples per operation, test client, one synthetic user/course/quiz, file-backed SQLite, CSRF on, Python 3.11.2, 2 logical CPUs, no network. Nearest-rank p95: login 100.003 ms, courses 4.677 ms, quizzes 5.565 ms. No unexpected HTTP statuses. | **Unverified acceptance**: no agreed representative normal load, concurrent users, network or deployment environment. Values are observations, not proof of the SRS target under normal load. |
| 02 Security | Every unauthorized test is denied; no protected data returned/changed. | `tests/test_core_nfr_evidence.py` verifies one missing-CSRF login POST, student GET of admin users, and missing-CSRF admin course POST; `tests/test_auth.py`, `test_results.py` and other tests exercise more boundaries. | **Partial**: three probes do not cover all admin endpoints, data ownership, CSRF-valid POSTs, threat modeling, secrets or production HTTPS. |
| 03 Reliability | 100% of confirmed test submissions retain expected answers, score and status on reload. | `test_confirmed_submission_persists_across_app_restart` uses file-backed SQLite and real CSRF, submits one synthetic attempt with three correct answers, creates a second app, then checks persisted answers/status/score. | **Partial**: one isolated case; no crash, restart during write, network failure, volume, backup or concurrent test; no overall acceptance claimed. |
| 04 Usability | At least 90% of representative participants complete core tasks unassisted. | UI and automated tests exist; no recorded participant study. | **Not verified**: recruit real representative users, agree tasks, obtain consent and record denominator, successes and obstacles. Do not fabricate participants. |
| 05 Data integrity | Invalid records rejected; valid intended relations preserved. | `test_foreign_key_integrity_rejects_missing_parent` attempts to insert a chapter with nonexistent course into SQLite and verifies rollback; `tests/test_models.py` and `database/schema.sql` supply further evidence. | **Partial**: one FK case and existing tests do not cover every relationship, concurrent race, constraint and migration. |

## Reproduce local checks

Install `requirements-dev.txt` in an isolated environment. For the three focused checks: `python -m pytest tests/test_core_nfr_evidence.py -q`. For the overall tests: `python -m pytest -q`. For the local probe: `python scripts/benchmark_core.py --samples 30 --output /tmp/quiz-latency.json`. The probe creates/deletes its own temporary database and should never use real credentials or data.

## Known test results and deployment

- Local full suite: **185 passed**. Local combined statement coverage of blueprints/repositories: **91%** (769 statements, 68 missed). The three focused NFR checks are included, but the new checks were not part of the earlier CI run.
- GitHub Actions [run 49405887931](https://github.com/Eng-OmarAli-146/CSAI203-Project/actions/runs/49405887931) for main merge commit `62b5edd` succeeded for dependency install, tests/coverage and Docker image **build**. That run does not include files created afterwards and does not show container execution or volume persistence.
- Docker, Podman and a Docker socket were unavailable in this local environment. `deployment/README.md` gives commands; someone with Docker must test build, HTTPS configuration, restart and retained SQLite/upload data before signing off.
