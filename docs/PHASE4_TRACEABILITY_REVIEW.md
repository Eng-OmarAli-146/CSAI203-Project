# Phase 4 traceability — working review, not a submission

This is a current-state review, not evidence of what was delivered at the historical Phase 4 deadline. The official PDF in Moodle, historical baseline, cover details, page formatting, team IDs and accepted scope must be confirmed by the team. The course prohibits direct copying from AI into deliverables; obtain instructor guidance and produce genuinely team-authored submission materials.

Current evidence: complete local suite on this working snapshot: **185 passed**, including 3 focused NFR checks added after the earlier main CI run. Existing requirements are described in the uploaded SRS; those PDFs have not been modified. Passing tests or having a file does not prove every acceptance scenario. Full independent feature-by-feature acceptance and a manual demonstration remain outstanding. Paths below are relative to the repository root.

| FR | Feature | Controller / service | Repository / model or DB | Test evidence | Current status |
|---|---|---|---|---|---|
| 01 | Login | `app/blueprints/auth_bp.py`, `app/services/auth_service.py` | `user_repository.py`; `user.py`, `user_session.py` | `tests/test_auth.py`, `tests/test_core_nfr_evidence.py` | Implemented in code; full acceptance pending |
| 02 | Logout | `auth_bp.py`, `auth_service.py` | `user_repository.py`; `user_session.py` | `test_auth.py` | Implemented in code; acceptance pending |
| 03 | Student accounts | `admin_bp/users.py`, `user_service.py` | `user_repository.py`; `user.py` | `test_users.py` | Implemented in code; acceptance pending |
| 04 | Role access | `app/utils/decorators.py`, protected blueprints | `user_repository.py`; `user.py` | `test_auth.py`, `test_core_nfr_evidence.py` | Implemented in code; exhaustive endpoint audit pending |
| 05 | Courses | `admin_bp/courses.py`, `course_service.py` | `course_repository.py`; `course.py` | `test_courses.py` | Implemented in code; acceptance pending |
| 06 | Chapters/topics | `admin_bp/content.py`, `content_service.py` | `content_repository.py`; `chapter.py`, `topic.py` | `test_content.py` | Implemented in code; acceptance pending |
| 07 | Resources | `admin_bp/content.py`, `content_service.py` | `content_repository.py`; `learning_resource.py` | `test_content.py`, `test_content_security_regression.py`, `test_content_transaction_regression.py` | Implemented in code; upload/storage deployment pending |
| 08 | Browse courses | `student_bp/courses.py`, `course_service.py` | `course_repository.py`; `course.py` | `test_courses.py` | Implemented in code; acceptance pending |
| 09 | Access content | `student_bp/content.py`, `content_service.py` | `content_repository.py`; chapters/topics/resources | `test_content.py` | Implemented in code; acceptance pending |
| 10 | Question bank | `admin_bp/questions.py`, `question_service.py` | `question_repository.py`; `question.py`, `question_option.py` | `test_questions.py` | Implemented in code; historical integrity cases require review |
| 11 | MCQ | same as FR-10 | `question_repository.py`; `question_option.py` | `test_questions.py`, `test_question_history_regression.py` | Implemented in code; changes blocked after an attempt |
| 12 | True/False | same as FR-10 | `question_repository.py`; `question_option.py` | `test_questions.py`, `test_question_history_regression.py` | Implemented in code; changes blocked after an attempt |
| 13 | Quiz creation | `quiz_bp.py`, `quiz_service.py` | `quiz_repository.py`; `quiz.py`, `quiz_question.py` | `test_quizzes.py` | Implemented in code; acceptance pending |
| 14 | Quiz configuration | `quiz_bp.py`, `quiz_service.py` | `quiz_repository.py`; `quiz.py` | `test_quizzes.py`, `test_quiz_start_edit_race.py` | Implemented in code; simultaneous configuration policies need more review |
| 15 | Start attempts | `attempt_bp.py`, `attempt_service.py` | `attempt_repository.py`; `quiz_attempt.py` | `test_attempts.py`, `test_concurrent_attempts.py`, `test_quiz_availability_race.py` | Implemented in code; concurrency coverage not exhaustive |
| 16 | Answer/submit | `attempt_bp.py`, `attempt_service.py` | `attempt_repository.py`; `student_answer.py` | `test_attempts.py`, `test_core_nfr_evidence.py` | Implemented in code; concurrent submission/save needs review |
| 17 | Timeout | `attempt_bp.py`, `grading_service.py` | `attempt_repository.py`; `quiz_attempt.py` | `test_attempts.py`, `test_hold.py` | Implemented in code; hold, grace and request-triggered expiry require SRS review |
| 18 | Grading | `attempt_bp.py`, `grading_service.py` | `attempt_repository.py`; answers/options/attempts | `test_attempts.py`, `test_core_nfr_evidence.py` | Implemented in code; legacy records need review |
| 19 | Student results/history | `result_bp.py`, `attempt_service.py` | `attempt_repository.py`; attempts/answers | `test_results.py` | Implemented in code; full privacy acceptance pending |
| 20 | Admin results and announcements | `result_bp.py`, `announcement_bp.py`; `attempt_service.py`, `announcement_service.py` | attempt and announcement repositories/models | `test_results.py`, `test_announcements.py` | Implemented in code; complete acceptance pending |

## Shared technical paths

All repository files referenced without a directory are under `app/repositories/`; model files are under `app/models/`; services under `app/services/`; blueprint names under `app/blueprints/`; tests under `tests/`. `database/schema.sql` includes `quiz_attempts.paused_at` as does `app/models/quiz_attempt.py`; `app/__init__.py` contains an upgrade for older databases missing it. This is a field-level observation, not a complete database/design consistency audit.

## Deferred / not yet evidenced

Historical Phase 4 completed/deferred list is **unverified**. Do not reconstruct it from the current code. Current pending work includes complete FR scenario verification, confirmed production deployment, broad concurrency testing, non-functional acceptance evidence and the Phase 5 final report. No real team member is attributed work based solely on the assigned area; see `docs/TEAM_RESPONSIBILITY_EVIDENCE.md`.
