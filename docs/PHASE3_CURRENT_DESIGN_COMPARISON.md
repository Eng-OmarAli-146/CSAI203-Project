# Phase 3 design versus current code — review findings

This is a review aid based on the repository implementation and original `CSAI203_Phase3_Design_Document_Flask.pdf`; it does not alter the original design or SRS PDFs and is not a replacement for a team-reviewed design submission. The course's AI and authorship rules apply. Line and flow observations below are not an exhaustive proof of every path.

## Six sequence diagrams: findings

| Original diagram (PDF page) | Source reviewed | Finding |
|---|---|---|
| Fig. 4 login (p.9) | `app/blueprints/auth_bp.py`, `app/services/auth_service.py` | Route is `POST /auth/login`; actual service is `AuthService.login`, not the diagram's `authenticate`. The service validates the password and creates the DB session; the controller invokes Flask-Login. Review sequence labels and errors. |
| Fig. 5 course/content (p.9) | `admin_bp/courses.py`, `admin_bp/content.py`, `course_service.py`, `content_service.py` | The new-course route is `POST /admin/courses/new`, not the figure's `/admin/courses`; course operations use `CourseService.create_course` / `update_course`, while chapters/topics/resources use `ContentService`. The figure is a simplified family of flows, not one literal endpoint. |
| Fig. 6 create quiz (p.10) | `quiz_bp.py`, `quiz_service.py` | Creation route is `POST /quizzes/new`, not `/quizzes/create`. Controller `quiz_new` delegates to `builder`, which uses `QuizService.save_quiz`; repository and validation logic should be shown accurately. |
| Fig. 7 start (p.10) | `attempt_bp.py`, `attempt_service.py` | Route is `POST /attempt/start/<quiz_id>` and service is `AttemptService.start_quiz`. It returns a redirect to the attempt page; availability is rechecked under the SQLite lock. This is not literally a single render response from start. |
| Fig. 8 submission (p.11) | `attempt_bp.py`, `attempt_service.py`, `grading_service.py` | Controller calls `AttemptService.submit`, which validates/saves then calls `GradingService.finalize`; expiration also uses request-triggered `finalize_if_expired`. The user reports one timed auto-submit passed. The figure omits the attempt service and the existing five-second time-over handling. |
| Fig. 9 announcements (p.11) | `announcement_bp.py`, `announcement_service.py` | Listing is `GET /announcements/`; creation is `POST /announcements/new`, not a generic POST to the listing. Actual methods include `list_all`, `list_published` and `save`. |

## Wireframes and data

- Login wireframe p.12 states accounts are created by Admin, but the current `app/templates/register.html` offers Student and code-protected Admin self-registration. The submitted design needs team/instructor review; do not silently alter the SRS originals.
- Quiz attempt wireframe p.13 and current `app/templates/student/quiz_attempt.html` need comparison for actual controls and layout; the current implementation has hold/resume behavior absent from the original diagram.
- Current `database/schema.sql` and `app/models/quiz_attempt.py` include `quiz_attempts.paused_at`; the original ERD p.15 and dictionary p.17 omit it. `tests/test_schema_alignment.py` compares the current ORM/DDL for tables, columns, foreign keys and unique indexes; CHECK expressions, ORM relationship semantics, production migrations and the full original dictionary are not verified by this test.
- Original figure 3 is a model/domain diagram, not a complete detailed MVC diagram. `docs/MVC_DESIGN_REVIEW.mmd` is a selected-flow review aid; it requires human verification and expansion before any submission.
- The remaining dashboard, course-content and quiz-builder wireframes are present in the original PDF, but a complete visual comparison and current screenshots have not been recorded. The design team should review all wireframes and submit a team-authored correction if permitted.
