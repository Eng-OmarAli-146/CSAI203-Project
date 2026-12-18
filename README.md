# Online Quiz & Learning Management System

CSAI 203 | Zewail City of Science and Technology | Fall 2026

A server-rendered Flask application aligned with the original 20-requirement SRS baseline. The review-only SRS v2.0 draft adds **FR-21 to FR-25** for catalog/content discovery, quiz filters, result filters, and announcement search; the corresponding flows are implemented and integration-tested in this branch. The original SRS and Phase 3 PDFs remain unchanged.

The Phase 4 core was **FR-01 to FR-12** (12 of the original 20 requirements). **FR-13 to FR-20** (quizzes, attempts, grading, results, announcements) were built ahead of that phase. For the proposed v2.0 bonus scope and its pending team/instructor review, see `docs/drafts/SRS_v2.0_REVIEW.md`, `docs/drafts/PHASE3_SDD_v2.0_REVIEW.md`, and `docs/drafts/BONUS_REPORT_v2.0_REVIEW.md`. These are working drafts, not approved course submissions.

**Stack:** Python 3, Flask (Blueprints), Jinja2 + Bootstrap 5, Flask-Login, Flask-WTF (CSRF), Flask-SQLAlchemy, SQLite, pytest.

## 1. How to run

```
python -m venv venv
venv\Scripts\activate            # Windows      (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python run.py                    # open http://127.0.0.1:5000  (the first run adds the sample data by itself)
python -m pytest                 # run the tests
```

The first time `python run.py` starts, it creates the tables and, if the database has no courses yet, adds the sample data (section 7).
You can also run `python seed.py` yourself. To delete everything and load the sample data again: `python seed.py --reset`.

**Getting in for the first time**
- **Sign up:** on the login page click **Create an account**, choose **Student** or **Admin**. A Student account needs no code.
  An **Admin** account needs the secret admin code (default `admin146@`, set in `config.py` as `ADMIN_SIGNUP_CODE`, or with the `ADMIN_SIGNUP_CODE` environment variable).
- **Log in:** choose **Log in as** Student or Admin. If the account has the other role, the page tells you which one to choose.
- **Sample data:** it is loaded by `python run.py` (first run) or `python seed.py`, and fills the database with data that looks like a system used for months (see section 7), including ready accounts:

| Role | Email | Password |
|---|---|---|
| Admin | admin@lms.test | Admin@1234 |
| Admin | admin2@lms.test | Admin@1234 |
| Student | student1@lms.test, student2@lms.test and 14 more students | Student@1234 |
| Deactivated students (cannot log in) | inactive@lms.test, mahmoud.zaki@lms.test | Student@1234 |

For the separate production WSGI entry point, persistent storage, HTTPS, and proposed container deployment, see [deployment/README.md](deployment/README.md). The development runner above seeds demo accounts and enables debug mode; do not expose it publicly.

## 2. MVC structure (Sections 4 and 5.1)

```
quiz_lms/
  run.py, config.py, seed.py, requirements.txt
  app/
    __init__.py        create_app(), extensions, blueprint registration, error pages
    models/            MODEL  : 13 SQLAlchemy tables (users, sessions, courses, chapters, topics,
                                resources, questions, question_options, quizzes, quiz_questions,
                                quiz_attempts, student_answers, announcements)
    core/              DatabaseConnection (Singleton): the one shared database session
    repositories/      MODEL  : database queries, one class per aggregate. RepositoryFactory (Factory)
                                creates them and each one takes its session from DatabaseConnection
    services/          MODEL  : business rules and validation (AuthService, UserService, CourseService,
                                ContentService, QuestionService, QuizService, AttemptService,
                                GradingService + MCQ/TrueFalse Strategy, AnnouncementService,
                                ResourceAccessAdapter for PDF/URL opening)
    blueprints/        CONTROLLER: auth_bp, admin_bp/, student_bp/, quiz_bp, attempt_bp, result_bp, announcement_bp
    templates/         VIEW   : Jinja2 + Bootstrap 5 (base.html, _sidebar.html, login.html, admin/, student/)
    static/            css/style.css, js/question_form.js, js/register_form.js, js/quiz_timer.js
    seeds/             sample data
    utils/             role_required decorator, ValidationError / NotFoundError, bounded search helpers
  database/schema.sql  the 13 tables
  tests/               pytest: services, authorization and routes
```

Request flow: **Browser -> Blueprint (controller) -> Service -> RepositoryFactory -> Repository -> DatabaseConnection (Singleton) -> SQLite**, and back as a rendered template.
Routes only read the form, call a service and render a template. They contain no SQL and no business rules.
Services raise `ValidationError`; the route shows the message with `flash()`.

## 3. Implemented requirements (traceability)

| FR | Requirement | Controller | Service | Repository | Tables | Templates | Tests |
|---|---|---|---|---|---|---|---|
| FR-01 | Login | auth_bp | AuthService | UserRepository | users, sessions | login.html | test_auth.py |
| Extra | Sign up with account type (Admin needs the admin code) and Log in as (not in the SRS) | auth_bp | AuthService, UserService | UserRepository | users | register.html | test_auth.py |
| FR-02 | Logout | auth_bp | AuthService | UserRepository | sessions | base.html (button) | test_auth.py |
| FR-03 | Student account management | admin_bp/users.py | UserService | UserRepository | users, sessions | admin/users.html, user_form.html | test_users.py |
| FR-04 | Role-based access | @role_required | - | - | users (role) | error.html (403) | test_auth.py |
| FR-05 | Course management | admin_bp/courses.py | CourseService | CourseRepository | courses | admin/courses.html, course_form.html | test_courses.py |
| FR-06 | Chapters and topics | admin_bp/content.py | ContentService | ContentRepository | chapters, topics | admin/content_manage.html, chapter_form.html, topic_form.html | test_content.py |
| FR-07 | Resource management | admin_bp/content.py | ContentService | ContentRepository | resources | admin/resource_form.html | test_content.py |
| FR-08 | Browse courses | student_bp/dashboard.py, courses.py | CourseService | CourseRepository | courses (ACTIVE) | student/dashboard.html, courses.html | test_courses.py |
| FR-09 | Access course content | student_bp/content.py | ContentService | ContentRepository | chapters, topics, resources | student/course_view.html, topic_view.html | test_content.py |
| FR-10 | Question bank | admin_bp/questions.py | QuestionService | QuestionRepository | questions, question_options | admin/question_bank.html, question_form.html | test_questions.py |
| FR-11 | MCQ questions | admin_bp/questions.py | QuestionService | QuestionRepository | question_options (is_correct) | admin/question_form.html, js/question_form.js | test_questions.py |
| FR-12 | True/False questions | admin_bp/questions.py | QuestionService | QuestionRepository | question_options (two rows) | admin/question_form.html | test_questions.py |

### Built ahead of the final phase (FR-13 to FR-20)

| FR | Requirement | Controller | Service | Templates | Tests |
|---|---|---|---|---|---|
| FR-13 | Quiz creation (course + questions from the bank, order, points) | quiz_bp | QuizService | admin/quiz_builder.html, admin/quizzes.html | test_quizzes.py |
| FR-14 | Quiz settings (time limit, attempts, result visibility, auto-submit, DRAFT/PUBLISHED) | quiz_bp | QuizService | admin/quiz_builder.html | test_quizzes.py |
| FR-15 | View and start quiz (eligibility, attempt limit, resume) | quiz_bp, attempt_bp | AttemptService | student/quizzes.html | test_attempts.py |
| FR-16 | Answer and submit (auto-save, ownership check) | attempt_bp | AttemptService | student/quiz_attempt.html, js/quiz_timer.js | test_attempts.py |
| FR-17 | Auto-submit on timeout | attempt_bp, result_bp | GradingService | (server rule) | test_attempts.py |
| FR-18 | Auto-grading and score | attempt_bp | GradingService | (server rule) | test_attempts.py |
| FR-19 | Results and history for a Student | result_bp | AttemptService | student/results.html, result_detail.html | test_results.py |
| FR-20 | Admin results and announcements | result_bp, announcement_bp | AttemptService, AnnouncementService | admin/results.html, announcements.html, admin/announcement_form.html | test_results.py, test_announcements.py |

### SRS v2.0 additions — FR-21 to FR-25 (bonus review scope)

| FR | Requirement | Controller | Service | Repository | Templates | Tests |
|---|---|---|---|---|---|---|
| FR-21 | Search active courses by title or description; inactive courses remain hidden | student_bp/courses.py | CourseService | CourseRepository | student/courses.html | test_bonus_search.py |
| FR-22 | Search active-course topic titles/text and resource titles | student_bp/content.py | ContentService | ContentRepository | student/content_search.html | test_bonus_search.py |
| FR-23 | Search published quizzes by quiz/course name and filter per-student state | quiz_bp | AttemptService | QuizRepository, AttemptRepository | student/quizzes.html | test_bonus_search.py |
| FR-24 | Filter personal result history; Admin filters attempts by quiz, student, and status | result_bp | AttemptService | AttemptRepository | student/results.html, admin/results.html | test_bonus_search.py |
| FR-25 | Search announcement title/message; Admin may filter status; Students see published only | announcement_bp | AnnouncementService | AnnouncementRepository | announcements.html | test_bonus_search.py |

## 5. Rules implemented from the SRS

- Passwords are stored only as Werkzeug hashes. Login errors are always the same message (wrong password, unknown email, inactive account).
- At login a random 64-character token is saved in the `sessions` table and only that token goes into the cookie. Deleting the row (logout, or deactivating a Student) ends the session at once.
- Every Admin route has `@role_required('admin')`, every Student route `@role_required('student')`. Wrong role gives 403, no session gives a redirect to the login page.
- CSRF token on every POST form (Flask-WTF `CSRFProtect`). `PRAGMA foreign_keys=ON` is enabled for every SQLite connection.
- The role of a new account is decided by server code, never copied from a form field. An Admin account through Sign up needs the admin code (compared in constant time). The answer key (`is_correct`) is never returned by `QuestionService.get_question_for_student`.
- True/False questions are stored as two `question_options` rows (True and False).
- Error pages (403, 404, 413, 500) show a plain message and never a stack trace.

## 6. Design decisions

- **Bonus design patterns:** grading delegates to interchangeable `MCQ` and `TRUE_FALSE` Strategy objects in `app/services/grading_strategies.py`; resource opening uses a common Adapter interface for uploaded PDFs and external URLs in `app/services/resource_access.py`. See `docs/drafts/BONUS_REPORT_v2.0_REVIEW.md` for rationale, trade-offs, and validation status.
- **Hold and resume:** a Student can leave a running quiz at any time (**Hold quiz** button, or just closing the page). The timer stops, the answers stay saved, and when the Student comes back the clock continues from where it stopped.
  The server does this with one extra column, `quiz_attempts.paused_at` (it is not in the SRS schema): the time away is added to `deadline_at` on return. A quiz on hold never expires.
  Closing the page is detected by the browser (best effort); the **Hold quiz** button is the sure way. Old database files get the column automatically.
- **Submit only when complete:** the Submit button stays disabled until every question has an answer, and the server refuses an incomplete submit too. The only exception is the time-over submit.
- **Deadline:** when a Student starts a quiz, the server stores `deadline_at`. The browser timer is only a help; every request checks the deadline again.
- **Timeout** (finalized on the next request): Auto-Submit ON -> the saved answers are graded (`AUTO_SUBMITTED`); OFF -> `EXPIRED` with score 0.
  Every chosen answer is auto-saved, and a late submit only counts the answers that were saved before the deadline.
- **Result visibility:** `AFTER_SUBMISSION` shows the score at once; `ADMIN_RELEASE` keeps it hidden (but stored) until the Admin presses **Release results**, which switches the quiz to `AFTER_SUBMISSION`.
- **Locked questions:** after a Student attempted a quiz, its questions can not be changed any more (settings can), and the quiz can not be deleted (set it to DRAFT instead).
- A Student only opens their own attempts; other attempts look like "not found". Announcements are read-only for Students (no replies).
- **Look and feel:** one theme in `static/css/style.css` (gradient navbar, coloured dashboard tiles, course cards, light and dark mode with the moon/sun button, button hover/press/ripple effects). Pages use Bootstrap 5 and Bootstrap Icons from a CDN, so an internet connection is needed to see the styles and icons.
- A course that still has chapters or quizzes cannot be deleted. The Admin must set it to INACTIVE instead.
- Deleting a chapter also deletes its topics and resources (and their uploaded PDF files).
- The order of chapters and topics is the `display_order` number typed by the Admin (the default is the next free number).
- URL resources must start with `http://` or `https://`. PDF uploads must have the .pdf extension and a PDF header, with a 10 MB limit.
- Questions used in a quiz with an existing attempt cannot be edited, to protect attempt history. Questions in quizzes without attempts can still be edited. This does not repair data changed before this protection was added.

## 7. Sample data (loaded automatically) and python show_data.py

| What | How many |
|---|---|
| Accounts | 2 Admins, 16 active Students, 2 deactivated Students |
| Courses | 6 (5 ACTIVE, 1 INACTIVE archived course) with 16 chapters, 32 topics, 11 link resources |
| Question bank | 45 questions (27 MCQ, 18 True/False) |
| Quizzes | 9 (8 PUBLISHED, 1 DRAFT), different time limits, attempt limits, result visibility and auto-submit settings |
| Old attempts | about 135 attempts over the last 4 months with 637 saved answers; statuses SUBMITTED, AUTO_SUBMITTED and EXPIRED; scores computed from the answer key |
| Announcements | 3 published, 1 draft |

The data is the same every time (fixed random seed). It is visible in the web pages: courses and content, the Question Bank, **Quizzes** (Admin), **Results** (Admin: all scores and a summary per quiz; Student: own history), and **Announcements**.
Two quizzes use "results hidden until released", and **Quiz 2: Normalization** is a DRAFT: publish it as Admin, then take it as a Student to show the whole flow.
`python show_data.py` prints the same data in the terminal, or open `instance/quiz_lms.db` with *DB Browser for SQLite*.
