# Bonus Work Report — v2.0

**Project:** Online Quiz & Learning Management System  
**Course:** CSAI 203 — Introduction to Software Engineering  
**Version:** 2.0 review draft  
**Prepared:** 2026-12-18  
**Status:** Working draft — not an approved course submission

> The repository summary of the course guide says the optional bonus covers Blueprints, Factory, Repository, two additional patterns, five new functional requirements with SRS/Design v2, integration tests, and coverage. The referenced source file `CSAI203_Course Project_2026.docx.pdf` is not present in this checkout, so its exact page structure, wording, and formatting could not be verified. This draft follows the categories preserved in `docs/PROJECT_VS_COURSE_REPORT_AR.md`; the team must compare it with the actual guide and course policy before approval.

## 1. Scope and summary

This branch adds a review candidate for the optional v2.0 bonus scope:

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

Search terms are trimmed, limited to 120 characters, and SQL wildcard symbols are escaped. Filters are read-only. Server-side visibility, role, course, and ownership checks are retained.

## 3. Phase 3 Design Document v2.0

`docs/drafts/PHASE3_SDD_v2.0_REVIEW.md` aligns design names with current code and includes:

- an updated MVC class diagram covering Blueprint function groups, services, repositories, models, the two new pattern families, and principal data multiplicities;
- updated baseline sequences for login, Admin content management, quiz configuration, attempt start, grading, and announcements;
- new sequences for course search, content search, quiz filters, result filters, and Adapter-based PDF/URL opening;
- pattern rationale, trade-offs, search/security boundaries, data compatibility, and unresolved SRS gaps.

The original Phase 3 PDF is preserved unchanged as source history. The v2.0 document is a review draft and needs team verification of the UML, official page limits, and submission format.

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

These are local results, not a GitHub Actions run. Coverage measures executed statements; it is not proof of complete acceptance, all security properties, production performance, usability, or all race conditions. The repository workflow `.github/workflows/core-checks.yml` now runs the complete suite, measures coverage across `app`, and builds a Docker image. No GitHub Actions run on this unpushed working snapshot is claimed.

## 6. GitHub and branch status

Changes were prepared on the active checkout `arena/fa659ee3-csai203-project`. No additional bonus branches or bonus pull requests are represented in this report, and no claim is made that branch/PR requirements in the course guide are satisfied. Confirm the official workflow, branch naming, PR retention, and integration rules with the team and actual course PDF.

## 7. Known gaps and review actions

1. The original FR-14 still requires quiz availability windows and date-order validation. The current model/UI do not implement scheduled start/end fields; the new FRs do not resolve this baseline gap.
2. Search lists are unpaginated; normal-load performance targets remain unmeasured.
3. No new database migration is required, but deployment-scale search performance has not been tested.
4. Exact course-guide report structure, font, length, naming, cover, rubric wording, branch rules, and submission path need verification against the missing PDF.
5. The original Phase 3 PDF and SRS source remain unchanged. Team/instructor review and any required team-authored revisions are pending.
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
