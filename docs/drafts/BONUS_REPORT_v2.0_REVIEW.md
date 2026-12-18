# Bonus Work Report — v2.0

## Cover information — team verification required

Zewail City of Science, Technology and Innovation

University of Science and Technology

School of Computational Sciences and Artificial Intelligence

CSAI 203 — Fall 2026 — Introduction to Software Engineering

**Project:** Online Quiz & Learning Management System

**Team number:** 1 (as supplied by the representative)

**Team members:** Omar Ali Ahmed — 202508054 (representative); Omar Mohammed Abdul Khaliq Abdou — 202510845; Alshimaa Hesham Hessin Abdelrhman — 202510194; Karen Ashraf Ragi Melad — 202507368

**Representative contact email:** s-omar.abdelrahman15@zewailcity.edu.eg

**Submission date:** To be supplied by team



> The representative stated that the materials were reviewed. Instructor acceptance is not established. The course guide (p.13) prohibits directly copying AI-generated content into course deliverables; comply with instructor guidance and prepare genuinely team-authored work.


**Project:** Online Quiz & Learning Management System  
**Course:** CSAI 203 — Introduction to Software Engineering  
**Version:** 2.0

**Prepared:** 2026-12-18  
**Status:** Reviewed by representative; instructor acceptance not established

> Course guide pages 8–10 require a checklist, pattern justification and trade-offs, updated class and sequence diagrams, and GitHub Actions coverage evidence. The representative has reviewed this material; instructor acceptance and compliance with course authorship rules are not established.

## 1. Scope and summary

The following optional v2.0 bonus scope is present in the project:

- **Five new functional requirements:** FR-21 to FR-25 add course discovery, learning-content search, quiz list filtering, result history filters, and announcement search.
- **Two additional design patterns:** Strategy-based grading for MCQ/True-False questions and an Adapter-based resource-opening interface for PDF and external URL resources.
- **Updated design material:** an implementation-aligned class diagram and eleven sequence diagrams are in `docs/drafts/PHASE3_SDD_v2.0_REVIEW.md`.
- **Automated checks:** 19 new tests cover the five search/filter flows and the two patterns; the complete suite currently reports 210 passing tests.

This work adds no schema migration or new role/question type. It does not claim that all original requirements or non-functional targets have been accepted.

## 2. SRS v2.0 — five new requirements

The original SRS baseline has FR-01–FR-20. `docs/drafts/SRS_v2.0_REVIEW.md` preserves that numbering and adds:

| Requirement | Implemented behavior | Main files |
|---|---|---|
| FR-21 — Course Catalog Search | Students search active courses by case-insensitive title/description; inactive courses remain hidden. | `student_bp/courses.py`, `CourseService`, `CourseRepository`, `student/courses.html` |
| FR-22 — Learning Content Search | Students search topic titles/text and resource titles within active courses, with hierarchy links. | `student_bp/content.py`, `ContentService`, `ContentRepository`, `student/content_search.html` |
| FR-23 — Quiz Discovery Filters | Students search published quiz/course names and filter course and per-Student state. | `quiz_bp.py`, `AttemptService`, `QuizRepository`, `student/quizzes.html` |
| FR-24 — Result History Filters | Students filter only their own results; Admins filter finalized rows by quiz, student, and status. | `result_bp.py`, `AttemptService`, `AttemptRepository`, result templates |
| FR-25 — Announcement Search | Both roles search title/message; Admins may filter status; Students always receive published-only rows. | `announcement_bp.py`, `AnnouncementService`, `AnnouncementRepository`, `announcements.html` |

Search terms are trimmed, limited to 120 characters, and SQL wildcard symbols are escaped. Filters do not directly edit the lists; quiz/result requests can also finalize expired attempts. Server-side visibility, role, course, and ownership checks are retained.

## 3. Phase 3 Design Document v2.0

`docs/drafts/PHASE3_SDD_v2.0_REVIEW.md` aligns design names with current code and includes:

- an updated MVC class diagram covering Blueprint function groups, services, repositories, models, the two new pattern families, and principal data multiplicities;
- updated baseline sequences for login, Admin content management, quiz configuration, attempt start, grading, and announcements;
- new sequences for course search, content search, quiz filters, result filters, and Adapter-based PDF/URL opening;
- pattern rationale, trade-offs, search/security boundaries, data compatibility, and unresolved SRS gaps.

The original Phase 3 PDF is preserved unchanged as source history. The representative has reviewed the v2.0 material; instructor acceptance of the UML, page limits, and submission format is not established.

## 4. Implementation — two additional patterns

### 4.1 Strategy: question grading

`app/services/grading_strategies.py` defines `GradingStrategy`, `MultipleChoiceGradingStrategy`, and `TrueFalseGradingStrategy`. `GradingService.grade` resolves a strategy with `strategy_for(question_type)` and applies it to each stored answer.

**Benefits:** the grading loop is independent of question-type rules; strategies are directly testable; unsupported types fail closed.  
**Trade-offs:** the two supported strategies currently share the same stored `is_correct` source, so the abstraction introduces a small amount of extra code. Any future type must be added to the selector and validated by the model/question service.

### 4.2 Adapter: resource opening

`app/services/resource_access.py` defines a shared `ResourceAdapter.open(resource)` contract, implemented by `UploadedPdfAdapter` and `ExternalUrlAdapter`, with `ResourceAccessAdapter` dispatching by resource type. The Student route performs the active-course check, then calls the adapter interface.

**Benefits:** the route is independent of file serving versus URL redirect mechanics; URL validation and response behavior are isolated.  
**Trade-offs:** a registry and adapter classes are more code than the former two-branch conditional; adding a resource type requires a new adapter/registration. PDFs remain locally stored and external websites remain outside the application's control.

### 4.3 Existing patterns present in the codebase

The application already uses Flask Blueprints for routing, `RepositoryFactory` to construct repositories, repository classes to isolate SQL access, and `DatabaseConnection` as a Singleton wrapper around Flask-SQLAlchemy. Their presence is described for traceability; this report does not claim that the course evaluator has accepted each pattern as bonus work.

## 5. Integration testing and coverage

Local verification on Python 3.11.2 in the repository environment:

| Check | Result |
|---|---|
| New FR integration tests (`tests/test_bonus_search.py`) | 10 passed |
| New Strategy tests (`tests/test_grading_strategies.py`) | 4 passed |
| New Adapter tests (`tests/test_resource_access_adapters.py`) | 5 passed |
| Complete test suite with coverage (`python -m pytest --cov=app --cov-report=term -q`) | **210 passed** in 98.20 seconds |
| Full application statement coverage | **94%** (2,312 statements; 130 missed) |

The preceding 98.20-second result is from an earlier local run. For the subsequent GitHub Actions run [50395339597](https://github.com/Eng-OmarAli-146/CSAI203-Project/actions/runs/50395339597), representative-supplied screenshots show 210 tests passed in 106.22 seconds and application statement coverage of 94% (2,312 statements, 130 missed). From the screenshot rows, the combined controller/blueprint and repository coverage is 91.95% (845 statements, 68 missed), calculated as (845 − 68) / 845. The 80% threshold is met by this calculation. The full screenshots and calculation appear in the evidence appendix. Coverage is not proof that all functional or non-functional requirements are accepted.

## 6. GitHub and branch status

PR [#18](https://github.com/Eng-OmarAli-146/CSAI203-Project/pull/18) merged bonus implementation from the retained branch `bouns` into main. Main commit `0af40e793f921cc2ade02873bde6f72e2be5b99f` includes that work and passed GitHub Actions. The branch is not clearly prefixed `bonus/` as in the course guide; whether the instructor accepts the existing name and history must be confirmed. The guide says dedicated bonus branches are mandatory and branches must be retained; do not delete or rewrite history to address this. Team contribution and individual evaluation remain separate questions.

## 7. Known gaps and review actions

1. The original FR-14 still requires quiz availability windows and date-order validation. The current model/UI do not implement scheduled start/end fields; the new FRs do not resolve this baseline gap.
2. Search lists are unpaginated; normal-load performance targets remain unmeasured.
3. No new database migration is required, but deployment-scale search performance has not been tested.
4. The guide specifies an official cover, report checklist, pattern trade-offs, UML, and screenshot plus summary of CI coverage. The CI screenshot appendix is included; verify team number format and contact before submission.
5. The original Phase 3 PDF and SRS source remain unchanged. The representative stated that the materials were reviewed; instructor review and any required team-authored revisions are not established.
6. This report does not fabricate team identities, contribution percentages, Moodle status, CI status, usability data, or instructor acceptance.

## 8. Files changed for this bonus review

- **Requirements/docs:** `docs/drafts/SRS_v2.0_REVIEW.md`, `docs/drafts/PHASE3_SDD_v2.0_REVIEW.md`, this report.
- **Search support:** `app/utils/search.py`; course, content, quiz, attempt/result, and announcement repositories/services/routes; Student/Admin templates and sidebar.
- **Patterns:** `app/services/grading_strategies.py`, `app/services/resource_access.py`; `GradingService` and the Student resource-open route.
- **Tests:** `tests/test_bonus_search.py`, `tests/test_grading_strategies.py`, `tests/test_resource_access_adapters.py`.
- **Traceability:** `README.md` updated with FR-21–FR-25 and the two pattern locations.

## 9. References

- `Online_Quiz_LMS_SRS_and_Design_Specification.pdf` — FR-01–FR-20 and NFR-01–NFR-05 baseline.
- `CSAI203_Phase3_Design_Document_Flask.pdf` — original Phase 3 SDD.
- `docs/PROJECT_VS_COURSE_REPORT_AR.md` — repository record of the previously extracted bonus categories; not a replacement for the course guide PDF.
- `tests/` — automated verification for the current code snapshot.

## 10. Guide-aligned checklist — items for team verification

| Bonus item | Observed in code / documents | Status for claim |
|---|---|---|
| 1A Blueprints | Domain blueprints registered by `create_app` | Present; diagrams, trade-offs and defense required. |
| 1B App Factory | `app.create_app(config_class=Config)` initializes extensions and registers blueprints; production/testing configs exist | Present; confirm isolation and guide wording. |
| 1C Repository | Database repository classes and factory exist | Partial verification: file writes/deletes remain in `ContentService`, and PDF sending is in `UploadedPdfAdapter`; guide asks for all database/file I/O behind repositories. Do not claim full compliance without review. |
| 1D Two patterns | Strategy and Adapter in `app/services/`; singleton wrapper also exists | Implemented candidates; verify architectural justification and diagrams for claimed patterns. |
| 2 Requirements evolution | FR-21–25, implementation/tests, draft SRS and design | Work present; final team-prepared PDFs, two use case diagrams/descriptions and pattern-aligned diagrams require verification. |
| 3 Integration and coverage | Flask test-client tests and CI workflow exist; run succeeded | CI screenshots supplied; controller/repository coverage calculated at 91.95% in the appendix. |

## 11. Updated diagram extracts for the report

The following embeds the detailed class diagram and selected sequence diagrams from the design review, rather than relying on a file link alone. Blueprint route boxes represent function groups, not Python classes. The team must independently verify and prepare all submitted diagrams; these are review materials.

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

### Application factory and Blueprint startup

```mermaid
sequenceDiagram
    participant Caller as Application entry point
    participant Factory as create_app(config_class)
    participant App as Flask app
    participant Ext as Flask extensions
    participant Routes as Domain Blueprints
    Caller->>Factory: create_app(config_class)
    Factory->>App: create app and load config
    Factory->>Ext: init_app(app)
    Factory->>App: initialize / upgrade database in app context
    Factory->>Routes: import Blueprints
    Factory->>App: register domain Blueprints
    Factory-->>Caller: configured app
```

## 12. Architecture pattern justification — review notes

- **1A Blueprints:** The factory registers authentication, Admin, Student, quiz, attempt, result and announcement blueprints. Domain-based routing improves navigation and separation of responsibilities; trade-offs include cross-module dependencies and the need for consistent authentication and shared error handling. Evidence: `app/__init__.py`, `app/blueprints/`.
- **1B Application Factory:** `create_app(config_class=Config)` loads configuration, initializes extensions, creates/upgrades database tables within an app context, and registers blueprints. It permits test configurations and multiple application instances; initialization and migration side effects need care in deployment and testing. Evidence: `app/__init__.py`, `config.py`, `tests/test_factory.py`.
- **1C Repository:** Concrete repositories encapsulate many SQLAlchemy queries; `RepositoryFactory` selects repository types. This centralizes queries and helps isolate persistence, but adds interfaces and indirection. It is not yet established that all storage I/O meets the guide's strict boundary: content uploads and deletes remain in `ContentService`, and serving PDF files is delegated to an adapter rather than a repository.
- **1D Strategy and Adapter:** See section 4 for concrete classes, interactions, benefits and trade-offs. `DatabaseConnection` is a singleton wrapper, but Flask-SQLAlchemy controls the underlying session/engine lifecycle; do not equate the wrapper with one global DB connection.

## 13. Submission naming and cover check

The course guide pp. 9–10 and 15–16 requires the official cover and the naming pattern below. The representative supplied team number 1 and the contact email; verify the exact Team ID format with the teaching team:

- `CSAI203_BonusReport_Team1_202508054.pdf`
- `CSAI203_SRS_v2_Team1_202508054.pdf`
- `CSAI203_Design_v2_Team1_202508054.pdf`
- `CSAI203_Bonus_Team1_202508054.zip`

The representative requested team number 1; check whether the teaching team expects a particular Team ID format. The bonus ZIP is a separate Moodle bonus submission and must include the bonus-integrated source and tests matching the repository bonus state. The CI screenshots are included; instructor acceptance and independent team authorship are not established. The team must follow the guide's academic-integrity rule when preparing its final submission.

## 14. Screenshot evidence files

The PDF version includes these representative-supplied screenshots and the calculation in its appendix. The screenshots are also stored separately for review:

- [Workflow success](../evidence/bonus-ci/01_workflow_success.png)
- [Test progress](../evidence/bonus-ci/02_test_progress.png)
- [Blueprint coverage](../evidence/bonus-ci/03_blueprints_coverage.png)
- [Repository and total coverage](../evidence/bonus-ci/04_repositories_total_coverage.png)

Test progress percentages indicate completion, not coverage. The CI screenshots document the run on commit `53ca2aa485cb3462bbc4bb2dcb7915bb73ef1ec7`; they are not a new run on this documentation commit.
