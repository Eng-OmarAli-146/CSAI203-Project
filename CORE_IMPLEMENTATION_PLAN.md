# Core implementation plan — review required

Scope: mandatory CSAI203 phases 1–5 only. Existing branch `arena/33f86067-csai203-project`; no commits or pushes without owner review. The course prohibits direct copying from AI tools into deliverables and identifies certain code-generation tools as cheating. Obtain instructor guidance and ensure all submitted work is genuinely the team's own; these working files are not a certification of eligibility.

## Checklist and sequence

1. Preserve baseline. Verify SRS FR-01–FR-20 against controller, service, repository, model, database and tests; record unverified edge cases rather than claiming completion.
2. Write failing regression tests for attempted-question edits, historical results, timer/hold, attempt concurrency and ownership before changing risky behavior. Make narrowly scoped fixes; do not lose existing data or weaken controls. Re-run the complete suite after significant changes.
3. Review production secrets, registration, CSRF, upload boundaries, persistent database/files, debug and demo seeding. Preserve development and testing workflows. Add container/deployment configuration, a safe environment template, and a push/PR CI workflow; report Docker and CI as unverified until actually run.
4. Compare Phase 2 SRS and Phase 3 design with the course outline, actual code and schema, documenting conflicts. In particular, check use-case descriptions/relationships, cover/page limits, detailed MVC class diagram, six sequences, wireframes, ERD and paused_at. Do not claim that academic diagrams/reports are valid without team review.
5. Prepare Phase 4 traceability and Phase 5 report and test evidence. Measure NFRs against the actual SRS criteria; representative-user usability requires real participants and performance requires an agreed environment. Do not invent results. Historical Moodle submissions, TA access, dates and individual understanding require manual evidence.
6. Package only after review; confirm all required files and exclusions, test archive, and distinguish unverified Docker/CI/deployment from passing tests. The official upload must match the actual main branch at submission time, which cannot be established from an uncommitted working branch.

## Testing plan

- Baseline and full pytest suite after each meaningful code stage.
- Test unauthorized and cross-user access, CSRF under production settings, input/upload validation, database constraints, concurrency, attempt deadlines, result immutability, startup config and seed safety.
- Record exact tools, dependencies, commands, results and limitations; never assert a CI run or a user study that did not occur.

## Team responsibilities

Historical assignments according to the supplied study guide: Omar—accounts/auth/foundation; Karen—courses/content/announcements; Omar Abdo—questions/quizzes; Shaimaa—attempts/grading/results. These are assignments, not proof of authorship of each file. Newly proposed work remains **unassigned and pending team acceptance**; no new work is attributed to any member without evidence.

## Documentation and delivery constraints

The Phase 2 document has a mismatched authentication use-case description and FastAPI references; use-case diagrams/descriptions and MVC design diagram need review. Covers, naming, IDs and historical submission state need team input. Any generated or revised content must be checked against course policy before submission. Do not include optional bonus deliverables in this phase.
