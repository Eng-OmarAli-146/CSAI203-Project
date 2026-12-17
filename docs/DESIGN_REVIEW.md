# Design consistency review — working notes, not an updated official design

For a later review of the six original sequence diagrams and identified discrepancies, see `docs/PHASE3_CURRENT_DESIGN_COMPARISON.md`. The original diagrams and formal team sign-off remain unchanged.

The original Phase 3 design PDF and both uploaded SRS PDFs are preserved. The course requires the actual team to understand and defend submitted work, and its AI policy prohibits direct copying from AI into deliverables. These notes are for review, not an approved design document or replacement for its required detailed MVC class diagram.

## Actual request paths to inspect

- Login: `app/templates/login.html` → `app/blueprints/auth_bp.py` (`login`) → `app/services/auth_service.py` (`AuthService.login`) → `app/repositories/user_repository.py` → `app/models/user.py`, `app/models/user_session.py`.
- Quiz creation: `app/templates/admin/quiz_builder.html` → `app/blueprints/quiz_bp.py` (`quiz_new`, `quiz_edit`, `builder`) → `app/services/quiz_service.py` (`QuizService.save_quiz`) → `app/repositories/quiz_repository.py`, `question_repository.py` → `app/models/quiz.py`, `quiz_question.py`, `question.py`.
- Attempt start: student quiz view → `app/blueprints/attempt_bp.py` (`start`) → `app/services/attempt_service.py` (`AttemptService.start_quiz`) → `app/repositories/attempt_repository.py`, `quiz_repository.py` → `app/models/quiz_attempt.py`, `quiz.py`. SQLite lock and recheck were added for selected race cases; this is not a claim that all races are resolved.
- Submission: `app/templates/student/quiz_attempt.html` → `attempt_bp.submit` → `AttemptService.submit` / `GradingService.finalize` → `attempt_repository.py` → `student_answer.py`, `quiz_attempt.py`, `question_option.py`.
- Resource access: `student_bp/content.py` → `ContentService.get_resource_for_student` → `content_repository.py` → `learning_resource.py`; PDFs use configured upload directory and links redirect after validation on creation.

## Database consistency checks completed

- `quiz_attempts.paused_at` appears in `database/schema.sql` and `app/models/quiz_attempt.py` and can be added to an older database by `app/__init__.py:upgrade_database`. The sequence of upgrading a real production database and backups has not been validated here.
- The schema and ORM contain question-to-quiz link data (`quiz_questions`), attempt data (`quiz_attempts`) and selected options (`student_answers`). Test evidence exists but full DDL comparison, all data types, constraints, associations and the ERD remain unverified.

## Phase 3 items still required

1. The original design p.8 figure is model/domain-only. A team-reviewed **detailed MVC class diagram** must show actual relevant controller/blueprint handlers, services, repositories, models and views, with their actual methods, attributes, meaningful associations and multiplicities. Function-based Flask handlers and template views should not be falsely represented as existing Python classes.
2. Verify six original sequence diagrams and their required description templates against real handler/method names and control flow. Confirm what happens to persisted answers, timer and result visibility.
3. Review all five-plus wireframes against current UI, and verify ERD/data dictionary against all actual model fields/constraints and `database/schema.sql`.
4. Apply official cover, team identifiers, naming, page limits and formatting to any team-authored submission; verify which original Phase 3 PDF was actually submitted.
5. Reconcile documented assumptions, data retention, concurrent save/finalize/hold, HTTP/HTTPS and deployment boundaries with evidence before sign-off.
