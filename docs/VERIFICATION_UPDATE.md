# Core verification update — working evidence, not final acceptance

This update accompanies the earlier reviews; it does not replace the official SRS, Phase 3 or Phase 4 submissions, or an instructor-approved team-authored final report. Do not copy AI output directly into coursework in violation of the course rules. Team members must review and defend their own work.

## Executed on the working branch

- The complete local test suite completed with **186 passed in 81.62 seconds** on Python 3.11.2. Combined statement coverage for `app/blueprints` and `app/repositories` was **91%**, 769 statements, 68 missed. This is not coverage of the whole application or proof of all 20 FR scenarios.
- `tests/test_schema_alignment.py` independently creates SQLite databases from `database/schema.sql` and the current ORM, then compares their table names, column names/types/nullability/defaults/primary-key ordinals, foreign keys and unique-index column sets. The check passed for the 13 current tables. It does **not** compare CHECK constraint expressions, SQLAlchemy relationship configuration, existing/migrated production databases, indexes that are not unique, ERD diagram layout, or other DB engines.
- `docs/MVC_DESIGN_REVIEW.mmd` is a Mermaid class-diagram **review aid** for selected core flows. It distinguishes grouped blueprint functions and templates from actual Python classes, and shows selected service/repository/model names and key database associations. It is not a complete MVC design, verified sequence diagram set, or a replacement for the team's Phase 3 design submission.
- GitHub Actions run [49410506726](https://github.com/Eng-OmarAli-146/CSAI203-Project/actions/runs/49410506726) passed tests/coverage and image build on main merge `8e3cfd50d7beef6cca8e8c43ca721fe390b02269`; it precedes this update. Docker image build is not a container runtime, volume persistence, TLS or backup test.

## Still requiring actual evidence or team action

1. Review and demonstrate all FR-01–20 scenarios, including ownership, expiry and history; the existing traceability and tests are partial. Concurrent save/finalize/hold and possible busy/lock errors remain open. The current hold behavior and five-second expiry grace require an agreed policy; no behavioral change was made without that decision.
2. Run the actual container, restart it without deleting the data volume, check both SQLite and uploaded files, test a restore and configure/test HTTPS on a real Docker host. Docker and Podman are unavailable in this environment; nothing here claims these tests passed.
3. Run representative normal-load performance and a real consenting-participant usability study, and complete security, reliability and integrity acceptance. The local sequential probe and isolated tests are not substitutes.
4. Complete and verify the detailed MVC design, all six sequence diagrams, wireframes, ERD and data dictionary with the actual implementation. The new diagram is limited to selected flows and needs team review.
5. Confirm actual historic Phase 4 Moodle submission; prepare team-authored, approved Phase 4/5 documents with official covers and 5–8 page final report, subject to course AI rules. Existing PDF drafts are not approved submissions.
6. Team members must confirm actual historical contributions, identity mappings, full names and IDs, team number and representative. An assigned module or uploader is not proof of authorship; no fabricated percentages or commits.
7. Produce and inspect the final ZIP from the **exact approved current main commit**, include all required final artifacts, check against that commit and Moodle rules, then submit and prepare the live demonstration. Earlier `artifacts/CSAI203_Core_REVIEW_NOT_FINAL.zip` is a non-final local review snapshot and does not constitute Moodle submission. TA access, deadline and Moodle evidence require team verification.

The original uploaded SRS PDFs and design PDF were not edited. See `docs/MANUAL_VERIFICATION_CHECKLIST.md` for reproducible manual procedures and `docs/TEAM_RESPONSIBILITY_EVIDENCE.md` for actual historical records. No bonus work is claimed.
