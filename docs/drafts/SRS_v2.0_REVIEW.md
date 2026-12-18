# Software Requirements Specification — v2.0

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
**Status:** Working draft for team and instructor review — not an approved submission

> Version 2.0 preserves the original FR-01–FR-20 baseline and adds FR-21–FR-25 for student discovery and list filtering. The original SRS/Design PDF is preserved unchanged. Team members must verify this draft against the official course rubric and their own implementation before using it.

## Revision history

| Version | Change |
|---|---|
| 1.0 | Original baseline: FR-01–FR-20 and NFR-01–NFR-05, as recorded in `Online_Quiz_LMS_SRS_and_Design_Specification.pdf`. |
| 2.0 | Adds five search/filter requirements, FR-21–FR-25. Existing non-functional requirements and FR-01–FR-20 remain the baseline. |

## 1. Introduction

### 1.1 Purpose

This specification describes the observable behavior and quality expectations for the web-based Online Quiz & Learning Management System (LMS). It is a shared basis for implementation, design, integration testing, and acceptance review.

### 1.2 Scope

The system supports two account roles: **Admin** and **Student**. Admins manage Student accounts, courses, learning content, questions, quizzes, results, and announcements. Students browse active courses, access their learning content, take available quizzes, and view results according to each quiz's visibility setting. The system grades supported multiple-choice (MCQ) and True/False answers on the server.

Version 2.0 adds searching and filtering to the course catalog, learning materials, quiz list, result history, and announcements. It does not add roles, question types, payments, email/SSO, discussions, or external LMS integration.

### 1.3 Terms

| Term | Meaning |
|---|---|
| Admin | Privileged user authorized to manage system records and review all quiz results. |
| Student | User who accesses active course material, attempts quizzes, and views permitted personal results. |
| Attempt | One Student's instance of taking a quiz. |
| MCQ | Multiple-choice question with one server-stored correct option. |
| Search term | Optional, trimmed keyword of at most 120 characters; matching is case-insensitive and literal for SQL wildcard characters. |
| Published quiz | Quiz in `PUBLISHED` status whose course is `ACTIVE`. |

### 1.4 References

- `Online_Quiz_LMS_SRS_and_Design_Specification.pdf` — original combined SRS/Design baseline (FR-01–FR-20, NFR-01–NFR-05).
- `CSAI203_Phase3_Design_Document_Flask.pdf` — original Phase 3 design, retained as historical input.
- Current Flask implementation under `app/` and integration tests under `tests/`.

## 2. Overall description

### 2.1 Product perspective

The product is a server-rendered Flask web application. Browser requests are handled by Flask Blueprints, application rules by services, data access by repositories, and persistence by SQLAlchemy/SQLite. Jinja2 templates render the user interface.

### 2.2 User classes

- **Admin:** manages learning data and assessments; can inspect all finalized results and manage announcement publication.
- **Student:** can access only active-course content, published quizzes for active courses, and the Student's own attempts/results.

### 2.3 Constraints and operational rules

1. The server is authoritative for authorization, deadlines, attempt counts, correctness, scores, and result visibility.
2. Student-facing question data must not disclose answer-key flags before allowed result disclosure.
3. Students must not access another Student's private attempt or result.
4. A Student-facing list must not expose inactive courses, drafts, or quizzes whose course is inactive.
5. Search parameters are GET filters and do not directly edit list records. Quiz and result list requests also check for expired attempts and can finalize them as a side effect; see `AttemptService.available_quizzes` and `results_for_student/results_for_admin`.
6. Search result visibility is governed by the same role and ownership rules as the unfiltered pages.

## 3. Specific requirements

### 3.1 Functional requirements

The following table lists all 25 requirements in the v2.0 set. FR-01–FR-20 retain the original scope; the five v2.0 additions are explicitly marked **NEW**.

| ID | Name | Requirement and acceptance criteria |
|---|---|---|
| FR-01 | Login | The system shall authenticate registered Admins and Students using the configured email/username and password. Valid users reach a role-appropriate page; invalid credentials and inactive accounts create no authenticated session and receive a generic error. |
| FR-02 | Logout | The system should allow an authenticated user to end the session. After logout, the session token is invalid and protected pages reject it. |
| FR-03 | Student Account Management | The system shall let an Admin create, view, update, and deactivate Student accounts. Required fields and uniqueness are validated; accepted changes persist. |
| FR-04 | Role-Based Access | The system shall restrict protected pages, actions, and private data by Admin/Student role. A Student cannot perform Admin actions; unauthenticated requests cannot access protected data. |
| FR-05 | Course Management | The system shall let an Admin create, view, update, and delete courses, subject to safe handling of referenced content. Valid edits persist and appear to authorized users. |
| FR-06 | Chapter and Topic Management | The system should let an Admin organize ordered chapters within courses and ordered topics within chapters. Invalid parent references are rejected and saved hierarchy is displayed in order. |
| FR-07 | Resource Management | The system shall let an Admin add, update, and remove supported PDF or URL resources associated with learning content. Invalid resource type/location is rejected; Students can open resources in active courses. |
| FR-08 | Browse Courses | The system shall let Students view active courses. Inactive courses are omitted; an empty catalog has a clear empty-state message. |
| FR-09 | Access Course Content | The system shall let Students open chapters, topics, and associated resources in active courses. The displayed hierarchy follows saved order and unavailable/inactive content is denied. |
| FR-10 | Question Bank | The system shall let an Admin create, view, update, and delete supported question-bank items. Invalid input is rejected and saved questions can be reused in quizzes. |
| FR-11 | MCQ Questions | The system should let an Admin create an MCQ with sufficient options and exactly one designated correct answer. Correctness is stored server-side. |
| FR-12 | True/False Questions | The system shall let an Admin create a True/False statement and designate True or False as the correct answer. Both options and the correct flag are stored. |
| FR-13 | Quiz Creation | The system shall let an Admin create a quiz, associate it with a course, choose question-bank items, and configure their order and point values. A publishable quiz has at least one question. |
| FR-14 | Quiz Settings | The system shall let an Admin configure supported time limits, attempt limits, availability periods, result visibility, and auto-submit policy. Values and date order shall be validated and enforced by the server. |
| FR-15 | View and Start Quiz | The system shall let Students view eligible quizzes and start or resume an attempt when permitted. The server checks publication, active course, remaining attempts, and current attempt state before creating an attempt. |
| FR-16 | Answer and Submit | The system shall let a Student answer MCQ/True-False questions, save answers, and submit. The server validates ownership, attempt state, selected options, and required completion before finalization. |
| FR-17 | Auto-Submit on Timeout | When enabled, the system shall finalize an expired attempt using answers saved by the deadline. An expired attempt cannot accept more answers; the configured no-auto-submit policy is applied when disabled. |
| FR-18 | Auto-Grading and Score | The system shall calculate finalized scores from server-stored correct answers and quiz-specific points. Client-provided score/correctness is ignored and repeat grading of unchanged data yields the same score. |
| FR-19 | Results and History | The system shall let a Student view only that Student's own finalized attempts and only expose scores/details when the quiz's visibility policy permits. |
| FR-20 | Admin Results and Announcements | The system shall let an Admin review finalized attempts/scores and create, edit, and delete announcements. Students can read published announcements only; Students cannot use Admin result or announcement actions. |
| FR-21 **NEW** | Course Catalog Search | The system shall let a Student search the active course catalog using a case-insensitive partial match on course title or description. An empty term displays all active courses. **Acceptance:** every returned course is active and matches title/description; inactive courses never appear; an unmatched term produces an empty-state message. |
| FR-22 **NEW** | Learning Content Search | The system shall let a Student search active-course topic titles/text and learning-resource titles by a case-insensitive partial match. Results identify the associated course/chapter/topic and link to the permitted content. **Acceptance:** blank terms do not expose the full content catalog; only content in active courses is returned; topic and resource matches are independently testable. |
| FR-23 **NEW** | Quiz Discovery Filters | The system shall let a Student search published quizzes by quiz or course title, filter by active course, and filter per-Student state (`AVAILABLE`, `IN_PROGRESS`, or `COMPLETED`). **Acceptance:** drafts and inactive-course quizzes are excluded; state reflects that Student's own current attempt/remaining-attempt count; filtering does not bypass start-time authorization or attempt limits. |
| FR-24 **NEW** | Result History Filters | The system shall let a Student filter personal results by quiz/course title and finalized status. The Admin shall be able to filter all finalized results by quiz, Student name/email, quiz/course title, and status. **Acceptance:** Student queries remain ownership-scoped; Admin results remain role-protected; hidden scores/details remain hidden regardless of query parameters. |
| FR-25 **NEW** | Announcement Search | The system shall let a user search announcement title/message. An Admin may additionally filter by publication status; a Student's search is always restricted to published notices. **Acceptance:** Student-supplied status parameters cannot expose drafts; Admin can distinguish draft and published matches; no-match feedback is clear. |

### 3.2 New search/filter interface contracts

All new query parameters are optional and do not change persistent records. Search terms are trimmed, bounded to 120 characters, and treated as literal text rather than SQL `%`/`_` patterns.

| Page / route | Parameters | Scope |
|---|---|---|
| `/student/courses` | `q` | Active courses only; title and description. |
| `/student/content/search` | `q` | Topics and resource titles in active courses only. |
| `/quizzes/` (Student view) | `q`, `course_id`, `state` | Published quizzes of active courses; attempt state computed for the authenticated Student. |
| `/results/` (Student view) | `q`, `status` | The authenticated Student's finalized results only. |
| `/results/` (Admin view) | `quiz_id`, `q`, `status` | Finalized results; Admin role required. |
| `/announcements/` | `q`; Admin only: `status` | Student results are always limited to published notices. |

### 3.3 New use cases introduced by FR-21–FR-25

#### UC-04 — Discover Courses and Learning Content

- **Primary actor:** Student.
- **Preconditions:** Student is authenticated.
- **Main flow:** Student opens the course catalog and optionally enters a term; the server returns active title/description matches. Student may open content search, enter a term, and choose a matching topic/resource with its course hierarchy.
- **Extensions:** Empty term displays all active courses but no unfiltered content results; no matches show an empty state; inactive course content is excluded.
- **Postconditions:** No records are changed; access remains limited to active courses.

#### UC-05 — Find and Filter Quizzes

- **Primary actor:** Student.
- **Preconditions:** Student is authenticated.
- **Main flow:** Student searches by quiz/course title and may select a course and personal quiz state. The system returns only published quizzes associated with active courses and computes state using that Student's attempts.
- **Extensions:** Unknown course/state filters are ignored or yield no additional results; start requests still undergo server-side availability and attempt-limit checks.
- **Postconditions:** Filtering does not create attempts. Before displaying the list, the server can finalize expired attempts for the student.

#### UC-06 — Filter Results

- **Primary actors:** Student or Admin.
- **Preconditions:** User is authenticated; Admin-only view requires Admin role.
- **Main flow:** Student filters personal results by query/status. Admin filters finalized attempts by quiz, Student, or status. The system applies ownership/role checks and each quiz's result-visibility setting before rendering score details.
- **Extensions:** No match returns an empty state; another Student's attempt remains inaccessible; hidden results stay hidden.
- **Postconditions:** Filtering does not directly edit results; checking for expired attempts can finalize them before results are displayed.

#### UC-07 — Search Announcements

- **Primary actors:** Student or Admin.
- **Preconditions:** User is authenticated.
- **Main flow:** User searches announcement title/message. Admin may select status; Student receives published notices only.
- **Extensions:** A Student-supplied status cannot broaden visibility; no match returns an empty state.
- **Postconditions:** Read-only search; no announcement is modified.

### 3.4 Non-functional requirements

The following NFRs are retained from v1.0. Their proposed numeric targets still require agreement with the deployment environment and documented acceptance evidence.

| ID | Requirement | Test method | Success criterion |
|---|---|---|---|
| NFR-01 | Performance: 95% of common requests complete within 2 seconds under agreed normal load. | Repeatable measurements for login, course browsing, and quiz lists; document load and hardware. | At least 95% of measured requests complete within 2 seconds. |
| NFR-02 | Security: reject unauthorized access to protected functions/private data. | Call Admin routes as Student and protected routes without a valid session. | Every unauthorized test is denied; no protected data is returned or changed. |
| NFR-03 | Reliability: preserve answers/results after confirmed submission. | Submit known attempts, reload them, and compare answers, score, and status. | 100% of confirmed submissions in the test match expected records. |
| NFR-04 | Usability: Students navigate courses and complete core quiz tasks through a consistent UI. | Task-based tests with representative users; record unaided completion. | At least 90% complete core tasks without help. |
| NFR-05 | Data Integrity: maintain valid relationships between users, courses, quizzes, attempts, and answers. | Attempt invalid foreign-key references and inconsistent records. | Invalid records are rejected and valid records preserve intended relationships. |

### 3.5 Acceptance and traceability for the new requirements

| FR | Implementation | Integration-test evidence |
|---|---|---|
| FR-21 | `CourseService.list_active`, `CourseRepository.list_active`, `student_bp.courses_list` | `tests/test_bonus_search.py::test_fr21_*` |
| FR-22 | `ContentService.search_student_content`, `ContentRepository.search_student_content`, `student_bp.content_search` | `tests/test_bonus_search.py::test_fr22_*` |
| FR-23 | `AttemptService.available_quizzes`, `QuizRepository.list_published_active`, `quiz_bp.index` | `tests/test_bonus_search.py::test_fr23_*` |
| FR-24 | `AttemptService.results_for_student/results_for_admin`, `AttemptRepository.list_finalized*`, `result_bp.index` | `tests/test_bonus_search.py::test_fr24_*` |
| FR-25 | `AnnouncementService.list_all/list_published`, `AnnouncementRepository`, `announcement_bp.index` | `tests/test_bonus_search.py::test_fr25_*` |

## 4. Review notes and open issues

1. **FR-14 is retained from the original SRS.** The current quiz model and UI still do not persist or enforce scheduled start/end availability periods. FR-21–FR-25 do not close that baseline gap. The team must implement it or seek an instructor-approved requirements decision; do not report it as complete based only on this v2.0 draft.
2. The added search lists are currently unpaginated. The 120-character bound limits query length but is not a substitute for a performance/load test at production scale.
3. Course guide pp. 9–10 requires two additional use case diagrams and corresponding IEEE descriptions. The following supplementary models are review material; the team must verify them and prepare its own final version alongside the original use case model.
4. Team identifiers, cover details, historical submissions, approval, and individual contribution records must be confirmed by the team; none are invented here.

## 5. Supplementary use case models for review (FR-21–FR-25)

The following diagrams model actor associations, not Python class relationships. They are conceptual review sketches; the team should check them, produce proper UML use-case diagrams and incorporate them with the original use case model. No `include`/`extend` relationship is asserted where a mandatory dependency has not been established.

### Diagram A — Student discovery

```mermaid
flowchart LR
    Student[Student]
    subgraph LMS[Online Quiz LMS]
      U21([UC-21 Search courses])
      U22([UC-22 Search learning content])
      U23([UC-23 Filter available quizzes])
    end
    Student --- U21
    Student --- U22
    Student --- U23
```

### Diagram B — Results and announcements

```mermaid
flowchart LR
    Student[Student]
    Admin[Admin]
    subgraph LMS[Online Quiz LMS]
      U24S([UC-24S Filter personal results])
      U24A([UC-24A Filter all results])
      U25([UC-25 Search announcements])
    end
    Student --- U24S
    Admin --- U24A
    Student --- U25
    Admin --- U25
```

### IEEE-style use case descriptions — review drafts

#### UC-21: Search courses
- **Related requirement / primary actor:** FR-21 / Student. **Trigger:** Student opens the catalog or submits a keyword.
- **Preconditions:** Authenticated Student. **Main flow:** (1) Student opens the course catalog. (2) Student may enter a keyword. (3) System normalizes it and queries active course titles/descriptions. (4) System presents matching active courses.
- **Alternative/exception flows:** A blank term returns active courses; no match displays the empty state. Inactive courses are not returned.
- **Postcondition:** Catalog records are unchanged. **Evidence:** `tests/test_bonus_search.py::test_fr21_*`.

#### UC-22: Search learning content
- **Related requirement / primary actor:** FR-22 / Student. **Trigger:** Student opens content search and enters a keyword.
- **Preconditions:** Authenticated Student. **Main flow:** (1) Student enters a keyword. (2) System searches topic titles/text and resource titles within active courses. (3) System displays results with hierarchy and links. (4) Student may open an allowed item.
- **Alternative/exception flows:** A blank term prompts for a keyword; no match displays the empty state. Inactive-course results are excluded.
- **Postcondition:** Search does not modify content. Access to the selected resource remains subject to the normal active-course check. **Evidence:** `test_fr22_*`.

#### UC-23: Filter quizzes
- **Related requirement / primary actor:** FR-23 / Student. **Trigger:** Student opens the quiz list or changes its filters.
- **Preconditions:** Authenticated Student. **Main flow:** (1) Student selects an optional search term, course, and/or state. (2) System checks that Student's expired attempts. (3) System obtains published quizzes in active courses and determines the Student's state for each. (4) System displays matching entries.
- **Alternative/exception flows:** No matches display an empty state; an invalid state is ignored. Starting/resuming still goes through server-side authorization, publication, and attempt-limit checks. Scheduled start/end windows are not yet implemented.
- **Postcondition:** No attempt is started by the filter. Expired attempts may be finalized during the list request. **Evidence:** `test_fr23_*`.

#### UC-24S: Filter personal results
- **Related requirement / primary actor:** FR-24 / Student. **Trigger:** Student opens results or submits a filter.
- **Preconditions:** Authenticated Student. **Main flow:** (1) Student supplies an optional quiz/course search and status. (2) System checks expired attempts belonging to that Student. (3) System queries only that Student's finalized attempts. (4) System displays matching rows while enforcing score visibility.
- **Alternative/exception flows:** No match displays the empty state; hidden scores remain hidden and another Student's results are not listed.
- **Postcondition:** Filtering does not directly edit a result; expired attempts can be finalized. **Evidence:** `test_fr24_student_*`.

#### UC-24A: Filter all results
- **Related requirement / primary actor:** FR-24 / Admin. **Trigger:** Admin opens results or submits a filter.
- **Preconditions:** Authenticated Admin. **Main flow:** (1) Admin enters a quiz/student term or selects a quiz/status. (2) System checks expired attempts. (3) System retrieves matching finalized attempts. (4) System displays rows and existing statistics.
- **Alternative/exception flows:** No matches display the empty state. Students do not receive the Admin view.
- **Postcondition:** Filtering does not directly edit a result; expired attempts can be finalized. **Evidence:** `test_fr24_admin_*`.

#### UC-25: Search announcements
- **Related requirement / primary actors:** FR-25 / Student or Admin. **Trigger:** User opens announcements or submits a search.
- **Preconditions:** Authenticated user. **Main flow:** (1) User enters optional text; an Admin may also select status. (2) System searches announcement title/message. (3) System displays matches scoped to the user's role.
- **Alternative/exception flows:** No match displays an empty state. A Student-supplied status does not expose draft announcements; only Admin can filter by status.
- **Postcondition:** Announcement records are unchanged by search. **Evidence:** `test_fr25_*`.
