# Phase 3 — Software Design Document v2.0

## Cover information — team verification required

Zewail City of Science, Technology and Innovation

University of Science and Technology

School of Computational Sciences and Artificial Intelligence

CSAI 203 — Fall 2026 — Introduction to Software Engineering

**Project:** Online Quiz & Learning Management System

**Team number:** Not supplied; ask the teaching team for an accepted alternative

**Team members:** Omar Ali Ahmed — 202508054 (representative); Omar Mohammed Abdul Khaliq Abdou — 202510845; Alshimaa Hesham Hessin Abdelrhman — 202510194; Karen Ashraf Ragi Melad — 202507368

**Representative contact email:** s-omar.abdelrahman15@zewailcity.edu.eg

**Submission date:** To be supplied by team



> Working material for team review, not an approved submission. The course guide (p.13) prohibits directly copying AI-generated content into course deliverables; the team must independently prepare its own final work in accordance with instructor guidance.


**Project:** Online Quiz & Learning Management System  
**Course:** CSAI 203 — Introduction to Software Engineering  
**Version:** 2.0 review draft  
**Prepared:** 2026-12-18  
**Status:** Working design for team/instructor review — not an approved submission

> This v2.0 review updates the selected MVC class and sequence design to match the current Flask code and the proposed SRS v2.0 additions FR-21–FR-25. The original `CSAI203_Phase3_Design_Document_Flask.pdf` remains unchanged and should be treated as the historical baseline. Verify every diagram against the checked-out code and official rubric before using it as a team submission.

## 1. Scope and system context

The system is a server-rendered Flask application with Admin and Student roles. Browser requests reach Flask Blueprints; services apply authorization/business rules; repositories query SQLAlchemy models; SQLite stores application records. Jinja2 templates render HTML. The search additions use GET filters and add no database tables. Quiz and results list requests may also finalize expired attempts as an existing side effect.

The design retains the existing layered MVC structure and adds two focused pattern implementations:

1. **Strategy:** question-type-specific grading is selected through `strategy_for(question_type)` and implemented by MCQ and True/False strategy classes.
2. **Adapter:** PDF delivery and external URL redirect are exposed through a stable `ResourceAccessAdapter.open(resource)` interface.

The code also contains the existing MVC/Blueprint, Repository, RepositoryFactory (Factory), and `DatabaseConnection` (Singleton) structures. This document describes what is present; it does not certify course-bonus eligibility.

## 2. Layer and requirement mapping

| Area | Current code | v2.0 changes |
|---|---|---|
| Student course catalog | `student_bp.courses_list` → `CourseService` → `CourseRepository` | FR-21: case-insensitive title/description search, active courses only. |
| Student learning content | `student_bp.content_search` → `ContentService` → `ContentRepository` | FR-22: search topic title/text and resource title in active courses. |
| Student quiz list | `quiz_bp.index` → `AttemptService` → `QuizRepository` + `AttemptRepository` | FR-23: title/course search, course filter, per-Student availability-state filter. |
| Results | `result_bp.index` → `AttemptService` → `AttemptRepository` | FR-24: personal filters for Students; quiz/student/status filters for Admins; preserve visibility and ownership rules. |
| Announcements | `announcement_bp.index` → `AnnouncementService` → `AnnouncementRepository` | FR-25: text search; Admin status filter; Student query stays published-only. |
| Grading | `GradingService` → grading strategy chosen from answer question type | New Strategy classes; stored answer key remains authoritative. |
| Resource open | `student_bp.resource_open` → `ContentService` → `ResourceAccessAdapter` | New PDF/URL adapters behind a single route-facing contract. |

### 2.1 Search behavior and trust boundaries

- Query terms are trimmed, bounded to 120 characters, and escaped so `%` and `_` are treated literally in SQL `LIKE` clauses (`app/utils/search.py`).
- Repository queries enforce the active-course/published scope. Filtering in a template is not used as an access-control boundary.
- Quiz state is computed for the current Student from that Student's attempts. The start route still performs its own server-side publication, course, attempt-limit, and concurrency checks.
- Result queries remain role/ownership scoped. Filtering cannot reveal hidden scores or another Student's result.
- Students cannot use a `status` query parameter to see draft announcements; Student listing uses the published-only repository method.

## 3. Updated MVC class diagram

The diagram groups route functions by their actual Blueprint module; a grouped route box is not a separate Python class. Domain entities are SQLAlchemy models. Multiplicities are shown on model associations, while service/repository arrows represent dependencies.

```mermaid
classDiagram
    direction LR

    class StudentRoutes {
      <<Blueprint functions: student_bp>>
      courses_list()
      content_search()
      course_view(course_id)
      topic_view(topic_id)
      resource_open(resource_id)
    }
    class QuizRoutes {
      <<Blueprint functions: quiz_bp>>
      index()
      quiz_new()
      quiz_edit(quiz_id)
    }
    class AttemptRoutes {
      <<Blueprint functions: attempt_bp>>
      start(quiz_id)
      attempt_page(attempt_id)
      save(attempt_id)
      hold(attempt_id)
      submit(attempt_id)
    }
    class ResultRoutes {
      <<Blueprint functions: result_bp>>
      index()
      detail(attempt_id)
      release(quiz_id)
    }
    class AnnouncementRoutes {
      <<Blueprint functions: announcement_bp>>
      index()
      announcement_new()
      announcement_edit(id)
    }

    class CourseService {
      +list_active(search)
      +get_active_course(course_id)
    }
    class ContentService {
      +search_student_content(search)
      +get_topic_for_student(topic_id)
      +get_resource_for_student(resource_id)
    }
    class AttemptService {
      +available_quizzes(student, search, course_id, state)
      +results_for_student(student, search, status)
      +results_for_admin(quiz_id, search, status)
      +start_quiz(student, quiz_id)
      +submit(attempt_id, student, answers)
    }
    class GradingService {
      +grade(attempt)
      +finalize(attempt, status, finished_at)
      +finalize_if_expired(attempt, grace)
    }
    class AnnouncementService {
      +list_all(search, status)
      +list_published(search)
    }

    class GradingStrategy {
      <<abstract>>
      +is_correct(answer)*
    }
    class MultipleChoiceGradingStrategy {
      +is_correct(answer)
    }
    class TrueFalseGradingStrategy {
      +is_correct(answer)
    }
    class ResourceAdapter {
      <<abstract>>
      +open(resource)*
    }
    class UploadedPdfAdapter {
      +open(resource)
    }
    class ExternalUrlAdapter {
      +open(resource)
    }
    class ResourceAccessAdapter {
      +open(resource)$
    }

    class RepositoryFactory {
      +get_repository(entity_type)$
    }
    class BaseRepository {
      +add(obj)
      +delete(obj)
      +commit()
      +rollback()
    }
    class DatabaseConnection {
      +get_session()
      +get_engine()
    }
    class CourseRepository {
      +list_active(search)
    }
    class ContentRepository {
      +search_student_content(search)
    }
    class QuizRepository {
      +list_published_active(search, course_id)
    }
    class AttemptRepository {
      +list_finalized_for_student(id, search, status)
      +list_finalized(quiz_id, search, status)
    }
    class AnnouncementRepository {
      +list_all(search, status)
      +list_published(search)
    }

    class User {
      user_id
      name
      email
      role
      is_active
    }
    class Course {
      course_id
      title
      description
      status
    }
    class Chapter {
      chapter_id
      course_id
      title
      display_order
    }
    class Topic {
      topic_id
      chapter_id
      title
      content
      display_order
    }
    class LearningResource {
      resource_id
      topic_id
      title
      resource_type
      location
    }
    class Question {
      question_id
      question_text
      question_type
      points
    }
    class QuestionOption {
      option_id
      question_id
      option_text
      is_correct
    }
    class Quiz {
      quiz_id
      course_id
      title
      status
      attempt_limit
      result_visibility
    }
    class QuizQuestion {
      quiz_id
      question_id
      display_order
      points
    }
    class QuizAttempt {
      attempt_id
      student_id
      quiz_id
      status
      deadline_at
      submitted_at
      score
      paused_at
    }
    class StudentAnswer {
      answer_id
      attempt_id
      question_id
      selected_option_id
      is_correct
    }
    class Announcement {
      announcement_id
      admin_id
      title
      message
      status
    }

    StudentRoutes --> CourseService
    StudentRoutes --> ContentService
    StudentRoutes --> ResourceAccessAdapter
    QuizRoutes --> AttemptService
    AttemptRoutes --> AttemptService
    ResultRoutes --> AttemptService
    AnnouncementRoutes --> AnnouncementService
    AttemptService --> GradingService
    GradingService --> GradingStrategy : selects by question_type
    MultipleChoiceGradingStrategy ..|> GradingStrategy
    TrueFalseGradingStrategy ..|> GradingStrategy
    ResourceAccessAdapter --> ResourceAdapter : delegates
    UploadedPdfAdapter ..|> ResourceAdapter
    ExternalUrlAdapter ..|> ResourceAdapter

    CourseService --> CourseRepository
    ContentService --> ContentRepository
    AttemptService --> QuizRepository
    AttemptService --> AttemptRepository
    AnnouncementService --> AnnouncementRepository
    RepositoryFactory ..> BaseRepository : constructs concrete repository
    CourseRepository --|> BaseRepository
    ContentRepository --|> BaseRepository
    QuizRepository --|> BaseRepository
    AttemptRepository --|> BaseRepository
    AnnouncementRepository --|> BaseRepository
    BaseRepository --> DatabaseConnection

    CourseRepository ..> Course
    ContentRepository ..> Chapter
    ContentRepository ..> Topic
    ContentRepository ..> LearningResource
    QuizRepository ..> Quiz
    AttemptRepository ..> QuizAttempt
    AttemptRepository ..> StudentAnswer
    AnnouncementRepository ..> Announcement

    Course "1" --> "0..*" Chapter : contains
    Chapter "1" --> "0..*" Topic : contains
    Topic "1" --> "0..*" LearningResource : provides
    Course "1" --> "0..*" Quiz : offers
    Quiz "1" --> "0..*" QuizAttempt : has attempts
    User "1" --> "0..*" QuizAttempt : student
    QuizAttempt "1" --> "0..*" StudentAnswer : records
    Quiz "1" --> "0..*" QuizQuestion : includes
    Question "1" --> "0..*" QuizQuestion : reused through
    Question "1" --> "2..*" QuestionOption : options
    User "1" --> "0..*" Announcement : admin
```

### 3.1 Class and pattern notes

- `RepositoryFactory.get_repository` returns a repository bound to `DatabaseConnection().get_session()` through `BaseRepository`.
- Services own use-case policy; route functions parse request parameters and render templates. Query filtering is performed in repositories, not solely in the browser.
- `GradingService.grade` resolves a `GradingStrategy` for each answer's `question_type`. Both strategies require an option belonging to the answer's question and rely on the persisted `is_correct` flag.
- `ResourceAccessAdapter.open` dispatches the stored resource to `UploadedPdfAdapter` or `ExternalUrlAdapter`. The latter accepts only an HTTP(S) URL with a hostname and no embedded username/password.
- New requirements add no database entities. `QuizAttempt.paused_at` is present in the current model/schema and remains relevant to existing hold behavior.

## 4. Updated sequence diagrams

The sequences below use actual current route/service/repository names. `SQLite` is the persistence boundary; template names identify rendered views and are not Python classes.

### 4.1 User login (baseline flow, names aligned to implementation)

```mermaid
sequenceDiagram
    actor User
    participant View as login.html
    participant Route as auth_bp.login
    participant Service as AuthService.login
    participant Repo as UserRepository
    participant DB as SQLAlchemy / SQLite

    User->>View: enter email/password and role
    View->>Route: POST /auth/login
    Route->>Service: login(email, password, login_as)
    Service->>Repo: get_by_email(email)
    Repo->>DB: SELECT active user/session data
    DB-->>Repo: user or none
    Repo-->>Service: user or none
    Service->>Service: verify password hash and role
    alt valid account
        Service->>Repo: add UserSession(token, expiry)
        Repo->>DB: INSERT session and commit
        Service-->>Route: user, token
        Route->>Route: session['sid'], login_user(user)
        Route-->>User: redirect to role-appropriate home
    else invalid credentials / inactive account
        Service-->>Route: ValidationError (generic credential error)
        Route-->>View: render login error, no session
    end
```

### 4.2 Admin manages a course or learning content (baseline flow)

```mermaid
sequenceDiagram
    actor Admin
    participant View as admin form
    participant Route as admin_bp route
    participant Course as CourseService
    participant Content as ContentService
    participant Repo as CourseRepository / ContentRepository
    participant DB as SQLAlchemy / SQLite

    Admin->>View: submit course/chapter/topic/resource form
    View->>Route: POST /admin/courses/new or content route (CSRF)
    Route->>Route: @role_required('admin')
    alt course form
        Route->>Course: create_course(title, description, status)
        Course->>Repo: add(course), commit()
    else chapter/topic/resource form
        Route->>Content: create/update use-case method
        Content->>Repo: add/update/delete entity
        Repo->>DB: INSERT/UPDATE/DELETE and commit
    end
    Repo-->>Route: persisted record / validation error
    Route-->>Admin: flash result and redirect to course/content list
```

### 4.3 Admin creates/configures a quiz (baseline flow)

```mermaid
sequenceDiagram
    actor Admin
    participant View as admin/quiz_builder.html
    participant Route as quiz_bp.quiz_new / builder
    participant Service as QuizService.save_quiz
    participant QuizRepo as QuizRepository
    participant QuestionRepo as QuestionRepository
    participant DB as SQLAlchemy / SQLite

    Admin->>View: choose course, settings, question order/points
    View->>Route: POST /quizzes/new (CSRF)
    Route->>Route: @role_required('admin')
    Route->>Service: save_quiz(..., rows)
    Service->>QuestionRepo: load and validate selected questions
    Service->>QuizRepo: lock existing quiz if editing, validate attempts
    Service->>QuizRepo: persist quiz and quiz_questions
    QuizRepo->>DB: commit transaction
    DB-->>Route: saved quiz / validation error
    Route-->>Admin: flash and redirect to /quizzes/
```

### 4.4 Student starts or resumes an attempt (baseline flow)

```mermaid
sequenceDiagram
    actor Student
    participant View as student/quizzes.html
    participant Route as attempt_bp.start
    participant Service as AttemptService.start_quiz
    participant QuizRepo as QuizRepository
    participant AttemptRepo as AttemptRepository
    participant DB as SQLite

    Student->>View: choose Start or Resume
    View->>Route: POST /attempt/start/{quiz_id}
    Route->>Service: start_quiz(current_user, quiz_id)
    Service->>Service: verify quiz published and course active
    Service->>AttemptRepo: finalize expired attempts for Student
    Service->>AttemptRepo: lock_quiz_for_start(quiz_id)
    Service->>QuizRepo: refresh_for_start(quiz)
    Service->>AttemptRepo: check running attempt and attempt count
    alt running attempt exists
        AttemptRepo-->>Service: existing attempt
    else eligible and no running attempt
        Service->>AttemptRepo: add QuizAttempt with server deadline
        AttemptRepo->>DB: INSERT and commit
    else unavailable or limit reached
        Service-->>Route: NotFoundError / ValidationError
    end
    Service-->>Route: attempt
    Route-->>Student: redirect to attempt page or quiz list
```

### 4.5 Submit, timeout, and strategy-based grading (baseline flow + Strategy)

```mermaid
sequenceDiagram
    actor Student
    participant Route as attempt_bp.submit
    participant Attempt as AttemptService.submit
    participant Grading as GradingService.finalize / grade
    participant Registry as strategy_for(question_type)
    participant Strategy as MCQ or TrueFalse strategy
    participant Repo as AttemptRepository
    participant DB as SQLAlchemy / SQLite

    Student->>Route: POST /attempt/{id}/submit (answers/time_over)
    Route->>Attempt: submit(id, current_user, parsed answers)
    Attempt->>Attempt: verify owner/state/deadline and persist allowed answers
    Attempt->>Grading: finalize(attempt, status)
    loop each saved answer
        Grading->>Registry: resolve answer.question.question_type
        Registry-->>Grading: concrete GradingStrategy
        Grading->>Strategy: is_correct(answer)
        Strategy-->>Grading: correctness from stored option
    end
    Grading->>Grading: calculate total from quiz-specific points
    Grading->>Repo: commit finalized status, score, and answer flags
    Repo->>DB: COMMIT
    DB-->>Route: finalized attempt
    Route-->>Student: redirect to permitted result/history view
```

### 4.6 Search the active course catalog (FR-21)

```mermaid
sequenceDiagram
    actor Student
    participant View as student/courses.html
    participant Route as student_bp.courses_list
    participant Service as CourseService.list_active
    participant Repo as CourseRepository.list_active
    participant DB as SQLAlchemy / SQLite

    Student->>View: enter keyword (or leave empty)
    View->>Route: GET /student/courses?q=...
    Route->>Route: normalize and bound search term
    Route->>Service: list_active(search)
    Service->>Repo: list_active(search)
    Repo->>DB: SELECT ACTIVE courses, optional title/description match
    DB-->>Repo: matching active courses
    Repo-->>View: ordered course rows
    View-->>Student: matching cards or empty state
```

### 4.7 Search learning content (FR-22)

```mermaid
sequenceDiagram
    actor Student
    participant View as student/content_search.html
    participant Route as student_bp.content_search
    participant Service as ContentService.search_student_content
    participant Repo as ContentRepository.search_student_content
    participant DB as SQLAlchemy / SQLite

    Student->>View: enter a topic, lesson, or resource keyword
    View->>Route: GET /student/content/search?q=...
    Route->>Service: search_student_content(normalized term)
    Service->>Repo: search_student_content(term)
    Repo->>DB: active-course topic title/text and resource-title queries
    DB-->>Repo: topic and resource matches with hierarchy
    Repo-->>View: separate topic/resource result lists
    View-->>Student: contextual links, no inactive-course rows
```

### 4.8 Search/filter the Student quiz list (FR-23)

```mermaid
sequenceDiagram
    actor Student
    participant View as student/quizzes.html
    participant Route as quiz_bp.index
    participant Service as AttemptService.available_quizzes
    participant QuizRepo as QuizRepository.list_published_active
    participant AttemptRepo as AttemptRepository
    participant DB as SQLite

    Student->>View: submit q/course_id/state filters
    View->>Route: GET /quizzes/?q=...&course_id=...&state=...
    Route->>Service: available_quizzes(current_user, filters)
    Service->>Service: finalize expired attempts for this Student
    Service->>QuizRepo: list_published_active(search, course_id)
    QuizRepo->>DB: SELECT published quizzes for active courses
    DB-->>QuizRepo: candidate quizzes
    loop each candidate
        Service->>AttemptRepo: count attempts and get running attempt for current Student
        AttemptRepo-->>Service: used count / current attempt
        Service->>Service: derive AVAILABLE, IN_PROGRESS, or COMPLETED
    end
    Service-->>View: rows matching Student-specific state
    View-->>Student: filtered list, start/resume still server-validated
```

### 4.9 Filter Student or Admin result history (FR-24)

```mermaid
sequenceDiagram
    actor User as Student or Admin
    participant View as results template
    participant Route as result_bp.index
    participant Service as AttemptService result query
    participant Grading as GradingService expiry check
    participant Repo as AttemptRepository
    participant DB as SQLAlchemy / SQLite

    User->>View: submit q/status, Admin may also select quiz_id
    View->>Route: GET /results/?q=...&status=...&quiz_id=...
    alt Student role
        Route->>Service: results_for_student(current_user, q, status)
        Service->>Grading: finalize_expired_for_student(current_user.id)
        Service->>Repo: list_finalized_for_student(current_user.id, q, status)
    else Admin role
        Route->>Service: results_for_admin(quiz_id, q, status)
        Service->>Grading: finalize_all_expired()
        Service->>Repo: list_finalized(quiz_id, q, status)
    end
    Repo->>DB: apply role/owner scope and finalized-status/search filters
    DB-->>Repo: matching finalized attempts
    Repo-->>View: rows plus visibility policy
    View-->>User: score only if role/owner and result policy allow
```

### 4.10 Search announcements (FR-25)

```mermaid
sequenceDiagram
    actor User as Student or Admin
    participant View as announcements.html
    participant Route as announcement_bp.index
    participant Service as AnnouncementService
    participant Repo as AnnouncementRepository
    participant DB as SQLAlchemy / SQLite

    User->>View: search title/message, Admin may select status
    View->>Route: GET /announcements/?q=...&status=...
    alt Admin
        Route->>Service: list_all(search, status)
        Service->>Repo: list_all(search, status)
        Repo->>DB: SELECT matching announcements with optional status
    else Student
        Route->>Service: list_published(search)
        Service->>Repo: list_published(search)
        Repo->>DB: SELECT matching PUBLISHED announcements only
    end
    DB-->>Repo: scoped rows
    Repo-->>View: announcements
    View-->>User: matching list or empty state
```

### 4.11 Open a PDF or external URL resource (Adapter)

```mermaid
sequenceDiagram
    actor Student
    participant Route as student_bp.resource_open
    participant Content as ContentService.get_resource_for_student
    participant Access as ResourceAccessAdapter.open
    participant Adapter as UploadedPdfAdapter or ExternalUrlAdapter
    participant Browser as Flask response / Browser

    Student->>Route: GET /student/resources/{id}/open
    Route->>Content: load resource and verify active course
    Content-->>Route: permitted resource
    Route->>Access: open(resource)
    alt PDF resource
        Access->>Adapter: UploadedPdfAdapter.open(resource)
        Adapter-->>Browser: send_from_directory(upload folder, stored filename)
    else URL resource
        Access->>Adapter: ExternalUrlAdapter.open(resource)
        Adapter->>Adapter: allow HTTP(S), hostname, reject credentials/invalid URL
        Adapter-->>Browser: redirect to external URL
    end
```

## 5. Pattern rationale and trade-offs

### 5.1 Strategy — question grading

- **Context:** `GradingService.grade` must evaluate answers using the question's type.
- **Participants:** `GradingService` (context), `GradingStrategy` (contract), `MultipleChoiceGradingStrategy`, `TrueFalseGradingStrategy`, and `strategy_for(question_type)` (selector).
- **Benefit:** the grading loop does not grow a branch for each supported question type; each algorithm can be tested directly and an unknown type fails closed rather than earning points accidentally.
- **Trade-off:** both current question types ultimately rely on stored `QuestionOption.is_correct`, so two strategies add a small amount of abstraction. A new type must be added to the selector and validated in the model/question service before it can be used.
- **Safety invariant:** the browser does not select a strategy or supply correctness; strategy selection uses the stored question record.

### 5.2 Adapter — resource opening

- **Context:** PDF files are served from the configured upload folder while URL resources redirect to an external HTTP(S) location.
- **Participants:** `ResourceAccessAdapter`, `ResourceAdapter`, `UploadedPdfAdapter`, `ExternalUrlAdapter`, and `student_bp.resource_open`.
- **Benefit:** the route now uses one `open(resource)` call and does not contain transport-specific branches. Type-specific response handling and URL checks are isolated.
- **Trade-off:** a registry and adapters are more code than a two-branch conditional; additional resource types require a new adapter and registration. PDF persistence remains local and external links are still dependent on the target site.
- **Safety invariant:** `ContentService.get_resource_for_student` checks the active-course boundary first; unknown/invalid resource types are rejected; PDF paths are passed to Flask's `send_from_directory`.

## 6. Data design and compatibility

FR-21–FR-25 use existing fields and add no schema migration. Search uses case-insensitive contains matching over current text fields. The model relationships remain:

| Relationship | Multiplicity | Implementation |
|---|---|---|
| Course–Chapter | 1 to 0..* | `chapters.course_id` |
| Chapter–Topic | 1 to 0..* | `topics.chapter_id` |
| Topic–LearningResource | 1 to 0..* | `resources.topic_id` |
| Course–Quiz | 1 to 0..* | `quizzes.course_id` |
| Quiz–Question | many-to-many via `QuizQuestion` | stores order and per-quiz points |
| User–QuizAttempt | 1 to 0..* | `quiz_attempts.student_id` |
| Quiz–QuizAttempt | 1 to 0..* | `quiz_attempts.quiz_id` |
| QuizAttempt–StudentAnswer | 1 to 0..* | `student_answers.attempt_id` |
| Question–QuestionOption | 1 to 2..* | correct-option flag remains server-side |

## 7. Review status and unresolved baseline items

1. The original SRS FR-14 requires quiz availability periods and date-order validation. The current quiz model/creation UI still lack scheduled start/end fields; this v2.0 design does **not** claim the gap is fixed.
2. Search-result pagination and performance under agreed normal load have not been implemented or measured.
3. The course guide pp. 8–10 requires the updated class and new sequence diagram to show the architecture and patterns claimed under 1A–1D. The team should verify that these diagrams accurately and completely show every claimed pattern and interaction, then prepare its own PDF.
4. This is an implementation-aligned design review, not a team/instructor acceptance. The team must check all UML names, multiplicities, page limits, covers, formatting, and course AI/authorship policy.

## 8. Application factory and Blueprint startup interaction (review)

```mermaid
sequenceDiagram
    participant Caller as Application entry point
    participant Factory as create_app(config_class)
    participant App as Flask app
    participant Extensions as db / csrf / login_manager
    participant Blueprint as Domain Blueprints
    Caller->>Factory: create_app(config_class)
    Factory->>App: Flask(__name__), load config
    Factory->>Extensions: init_app(app)
    Factory->>App: create tables / upgrade database in app context
    Factory->>Blueprint: import domain Blueprint instances
    Factory->>App: register_blueprint for each domain
    Factory-->>Caller: configured app
```

`create_app` accepts a configuration class, not the literal `config_name` signature in the guide. It initializes the database schema in the application context; verify whether the instructor considers this sufficient isolation. `RepositoryFactory` is a separate factory for repositories, not the Flask application factory. The `DatabaseConnection` wrapper is a singleton, but the SQLAlchemy extension/session lifecycle remains managed by Flask-SQLAlchemy. File I/O in `ContentService` and `UploadedPdfAdapter` means complete repository isolation is not yet established.
