# Core work — review and change report

This is a work-in-progress review record, not a claim that the project is ready for submission. Work is on `arena/33f86067-csai203-project`; consult Git history and GitHub for its current commit, push and pull request status. No direct change to main was made by this work. The course's AI and authorship rules require instructor guidance and genuine team work; do not submit generated content as the team's own without establishing what is permitted. New tasks remain unassigned, not attributed to any team member.

## Changes to existing files

| File | Change | Reason / limitation |
|---|---|---|
| `app/repositories/question_repository.py` | Query whether a question is linked to an attempted quiz and obtain a SQLite write lock before editing. | Helps protect historical attempts, including a tested concurrent start/edit case; does not repair older data or establish safety for other databases. |
| `app/repositories/attempt_repository.py` | Acquire a SQLite write lock before checking running attempts and limits. | Serializes competing quiz starts through the same database. Lock contention and other database backends are not fully tested. |
| `app/services/attempt_service.py` | Acquire the quiz write lock before checking existing attempts and creating a new one. | A file-backed SQLite regression with two concurrent sessions resumes the same attempt instead of creating two. |
| `app/blueprints/attempt_bp.py` | Show a finished-attempt warning rather than a misleading hold success message. | Does not change the existing timeout or pause policy. |
| `app/services/content_service.py` | Validate URL parsing, restrict file deletion to uploads, and clean up new PDFs if database persistence fails. | Prevent malformed URL crashes, unsafe deletion from corrupted paths, and common orphan file scenarios. Filesystem and database cannot form a single atomic transaction. |
| `app/services/question_service.py` | Reject changes to an existing MCQ or true/false question when a linked quiz has any attempt. | Avoid replacing answer options or changing correctness after attempts. This restricts editing; review this policy with the team. It cannot repair already-corrupted history or eliminate concurrent race conditions. |
| `app/__init__.py` | For production config only, require nonempty non-development secret key and admin registration code. | Fail rather than run production with known development defaults; does not assess password strength. |
| `config.py` | Add production settings for environment-provided secret, admin signup code, database and upload location, plus secure session cookie attributes. | The existing development/test defaults are unchanged. Production cookies require HTTPS. SQLite remains the only verified database. |
| `requirements.txt` | Add Gunicorn 23.0.0. | A production WSGI server for the proposed container. Dependency installation succeeded in the audit venv; container execution remains unverified. |
| `README.md` | Describe attempted-question edit restriction and link deployment notes. | Replace the now-outdated warning and distinguish development startup from deployment. |

## New files

| File | Purpose |
|---|---|
| `CORE_IMPLEMENTATION_PLAN.md` | Core-only checklist, testing/documentation plan and historical responsibility cautions. |
| `tests/test_question_history_regression.py` | Two attempted-question edit regressions and an unattempted edit check; first run produced 2 failures, 1 pass before the guard. |
| `tests/test_production_config.py` | Three production configuration startup/cookie checks; initially failed at collection before production config existed. |
| `tests/test_content_security_regression.py` | Malformed URL and upload deletion boundary regressions; initially four failures. |
| `tests/test_content_transaction_regression.py` | Failed create and replacement commits clean up newly uploaded files; initially two failures. |
| `tests/test_concurrent_attempts.py` | Two simultaneous file-backed SQLite sessions starting the same quiz; initially produced duplicate attempts. |
| `tests/test_question_start_race.py` | Concurrent question edit and quiz start ordering in separate SQLite sessions; initially failed. |
| `tests/test_attempt_route_regression.py` | Cross-student hold denial and accurate message when an attempt already expired; message test initially failed. |
| `wsgi.py` | Production application entry point without automatic demo seeding. |
| `Dockerfile` | Proposed non-root Python/Gunicorn image with persistent `/data` location. Docker build/run unverified. |
| `.dockerignore` | Exclude local state, secrets and caches from Docker build context. |
| `.env.example` | Blank secret placeholders and container paths; no actual credentials. |
| `.gitignore` | Ignore local secrets, SQLite data and Python artifacts; retain `.env.example`. |
| `.github/workflows/core-checks.yml` | Proposed push/PR tests, local-style coverage and Docker build; no successful GitHub run verified at the time of this report. Coverage is reported on request and does not claim any bonus. |
| `deployment/README.md` | Production/HTTPS/persistence and container instructions and explicit verification limits. |
| `CORE_CHANGE_REPORT.md` | This review report. |

## Actual tests and verification

- After question-history guard: **164 passed** with `python -m pytest -q -p no:cacheprovider`.
- After production config: **167 passed** with the same command.
- After Gunicorn dependency and workflow draft: dependencies installed in an external Python 3.11 environment; full run with `--cov=app/blueprints --cov=app/repositories` and no pytest cache: **167 passed**, combined 91% (752 statements, 69 missed). This local percentage is not CI evidence and is not a bonus claim.
- After security, concurrency and hold-message changes, full suite with the same coverage targets: **178 passed**, combined 91% (760 statements, 68 missed). The concurrent regressions use two SQLite sessions and do not prove safety for all workloads.
- WSGI smoke check with temporary SQLite DB and temporary non-default test secrets: application created, `debug=False`, zero seeded users, secure session cookie enabled, GET `/auth/login` returned HTTP 200. This is not a deployment or browser HTTPS test.
- Docker executable unavailable locally. GitHub Actions run 49393470039 succeeded on commit eb414e0, including tests/coverage and Docker image build; container execution and persistence were not verified. The later changes below had not run on GitHub when this report was updated. No NFR is certified by these tests alone.

## Remaining mandatory work / limitations

- Per the owner's instruction the uploaded SRS PDFs must not be modified. Their known issues and the design PDF's official covers, IDs, MVC class diagram, sequence templates, ERD/schema reconciliation and page limits require team review.
- Phase 4 implementation report and standalone 5–8 page Phase 5 final report have not been completed. Historical Phase 1 and Moodle/TA records, individual contributions and demo are not verified.
- No representative-user usability study, agreed normal-load performance test, complete NFR evidence, Docker container run, HTTPS deployment, or final ZIP has been performed. A GitHub CI run passed for eb414e0; later changes are not yet in that run.
- Competing starts and one attempted-question edit/start race now have SQLite locks and regression tests, but other concurrent workflows, lock contention, portability, hold/timeout policy, legacy question history, full authorization and all SRS acceptance scenarios remain to be investigated; one worker alone does not guarantee serialization.
- Separate team workload PDF, named official reports and final compliance matrix remain outstanding; real IDs, accepted responsibilities, instructor guidance and actual submission context are needed. Do not fabricate them.
- The course requires the final Moodle archive match the actual main branch; a working-branch state that has not been reviewed, committed and integrated cannot establish that.

## Subsequent uncommitted quiz-concurrency changes

These changes were prepared on the current branch for owner review. Consult Git history for their current commit and push status. Uploaded SRS files are unchanged.

| File | Change / evidence |
|---|---|
| `app/repositories/quiz_repository.py` | Add SQLite write-lock and refresh helpers for quiz editing, deletion and start availability. |
| `app/services/quiz_service.py` | Lock and refresh an existing quiz before editing its question links or checking whether it can be deleted. |
| `app/services/attempt_service.py` | After acquiring the start write lock, refresh quiz and course, and reject deleted/unpublished/unavailable data. |
| `tests/test_quiz_start_edit_race.py` | File-backed SQLite concurrent edit/start regression; failed before the fix. |
| `tests/test_quiz_availability_race.py` | Concurrent unpublish/course deactivation before lock regression; both cases failed before refresh/recheck. |
| `tests/test_quiz_delete_start_race.py` | Concurrent quiz deletion/start regression; initially hit a foreign-key integrity error. |
| `CORE_CHANGE_REPORT.md` | Record these changes and the previously verified GitHub Actions result. |
| `deployment/README.md` | Update the note to reflect successful CI on the earlier commit, without claiming a container run. |

Full suite after the changes: **182 passed**, local combined controller/repository coverage **91%** (769 statements, 68 missed), Python 3.11 with the repository's dependency versions. These tests use two SQLite sessions; they do not prove all concurrent operations or other database engines. Quiz status, deletion, start and question edits still require comprehensive stress and policy review. Finalization/save/hold request concurrency and timeout semantics remain unverified. No Docker run, representative usability study or performance acceptance test is claimed.
