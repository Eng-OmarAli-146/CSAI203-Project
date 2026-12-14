# Team responsibilities and GitHub evidence — working record

Sources: user-provided member numbering; `دليل المذاكرة وتقسيم الشغل - Quiz LMS.pdf` (36 pages); GitHub API non-merge commits reachable from baseline `e1c9c6a08ee6f421a5a536d6a588f3e28947818c` and PRs 1–7. Fetched during this working session. This is a review aid, not a certified record of all personal work.

The guide assigns study/work areas; Git records which account authored a commit that added, modified, renamed or removed a file. Neither establishes that the account holder wrote every line, that another person did not contribute, or that an assignee personally completed all assigned work. Commit messages generally say “Add files via upload”. Account-to-person mappings below for Karen, Omar Abdo and Shaimaa are inferred from account names and guide assignments and **need confirmation by the team**; Omar Ali confirmed his own account. Files may have been modified in later commits by others. Empty `.gitkeep` and deleted or renamed historical entries are included and must not be misread as current files.

The AI-assisted changes on this session were committed by the authenticated Omar Ali account in `eb414e0` and `a015122`, and merged via PRs #8 and #9. Account attribution records how changes were uploaded; it does not mean Omar personally authored the AI-assisted changes. The new tests and benchmark prepared after those PRs were unassigned when this record was created. No member is represented as having accepted or performed new work without confirmation.

PR evidence: Karen account PR #1 adds `app/blueprints/announcement_bp.py`; PR #2 API lists no changed files; PR #3 adds seven test files. Shaimaa-named account PR #4 adds `seed.py` and `show_data.py`; #5 adds student dashboard controller; #6 adds attempt/result controllers; #7 adds attempt/answer models. Other files below came through individual commits, not necessarily through those PRs.

## Responsibility summary

| Member | Assigned responsibility from guide | GitHub account in inspected commits | Mapping status |
|---|---|---|---|
| Omar Ali | Core/auth/accounts/roles and shared foundation | `Eng-OmarAli-146` | Owner confirmed |
| Karen | Courses/content/announcements | `s-karenragi-cmyk` | Inferred; team confirmation needed |
| Omar Abdo | Question bank/quizzes | `omarabodouswd-del` (GitHub name Omar Abdou) | Inferred; team confirmation needed |
| Shaimaa | Attempts/grading/results and dashboards | `s-alshimaaabdelrhman-oss` (GitHub name Alshimaa Hesham) | Inferred; team confirmation needed |

## 1. Omar Ali — foundation, accounts, authorization

FR-01–FR-04; authentication, roles, core architecture, shared UI and tests; guide pp. 10–17.

Account in GitHub evidence: `Eng-OmarAli-146`. Historical changed-file entries: 76.

| File in commit history | Observed commit(s) and status |
|---|---|
| `docs/.gitkeep` | [a676a493](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/a676a493a7e1e49ec41f9ecbfcbe7ac4c4159650) (added), [a9869e20](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/a9869e209c4337fb3b4b52035e134dd4fde12f5c) (removed), [1e69862d](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/1e69862dc4392550693ba826706b1101d3cdd368) (added), [ef9a1836](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/ef9a18362a8fdd4999531d527e3b0ea2a09cb606) (removed) |
| `src/.gitkeep` | [af5ba0f2](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/af5ba0f2b046a0944009919aeb592f9c90f7d140) (added), [c679a3a2](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/c679a3a26d944408705e0098fea280d4ffeb5de2) (removed) |
| `tests/.gitkeep` | [4d2aca43](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/4d2aca430db2233b972ecf06ed595db3a57ee689) (added), [db309f30](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/db309f303491922c4c82cc1a3a8ac8af6aa83fc4) (removed), [ac18b837](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/ac18b8373ec59e0d17dcee96dee98b6dca1c80d6) (added) |
| `deployment/.gitkeep` | [8734344f](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/8734344f5624c6d3edaafb3f8ca17e29657d7f93) (added), [1902e3c7](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/1902e3c75a4cbe75bfeb6d05edd4d4ffdb4567d5) (removed) |
| `SWE project.pdf` | [362011ff](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/362011ffbf5668d307cdc3b34ea95098a789e0c2) (added) |
| `Phase 2.pdf` | [ca0df94b](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/ca0df94b4d0e5dc2c94c6044f2aa2faf2920e232) (renamed) |
| `CSAI203_Phase3_Design_Document_Flask.pdf` | [06c055cd](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/06c055cd2c301b1141880a65e3e6c8404c7d213c) (added) |
| `Online_Quiz_LMS_SRS_and_Design_Specification.pdf` | [06c055cd](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/06c055cd2c301b1141880a65e3e6c8404c7d213c) (added) |
| `app/.gitkeep` | [5d8bd8ac](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/5d8bd8aca0aa0430a5265e21986b7e6a3581423c) (added), [6311ecb0](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/6311ecb07bfd332fe2d91a9ee8f33a9655bf70d0) (removed) |
| `app/blueprints/.gitkeep` | [f5feb5ea](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/f5feb5ea733b244a5b1721b1dae3457976f186f5) (added), [7929a4c4](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/7929a4c43210def4dc29295d2dabf275457e76e5) (removed) |
| `app/core/.gitkeep` | [4dee2748](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/4dee2748408081fc8a11fd0d9f699418d515342b) (added) |
| `app/models/.gitkeep` | [51cd3598](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/51cd3598bd2c11d18d6e9ac27aa08698ae27b3c4) (added) |
| `app/repositories/.gitkeep` | [5aa50866](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/5aa5086665713bacf0eceed66a2ae1fa5aa9aa89) (added) |
| `app/seeds/.gitkeep` | [67bb9543](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/67bb9543089ef8d22851a3d8f4ec4407253a0f09) (added) |
| `app/services/.gitkeep` | [1cb23f65](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/1cb23f65d6edf7d6bb1ab39543c7c7e439622f3d) (added) |
| `app/templates/.gitkeep` | [14943fed](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/14943fed04d2a9e45459c46e65e71cd71fc28f1d) (added) |
| `app/utils/.gitkeep` | [51f1a286](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/51f1a2864328ab30a7a92e8fff29167e4eebc734) (added) |
| `database/.gitkeep` | [5958ca74](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/5958ca742205aab74fd87155808441cec2b28e23) (added) |
| `database/.gitkeep1` | [a9805b29](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/a9805b29611e91f20144dab45aea790d3996f2ec) (added), [e8707e0b](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e8707e0b803a927db5d75168e2db89ab7b9753c5) (removed) |
| `app/blueprints/admin_bp/.gitkeep` | [ec4c97cc](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/ec4c97cc3b0709d8fdf5f6d2700e0bdd0e93c335) (added) |
| `app/blueprints/student_bp` | [cadb09cb](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/cadb09cb75051fe3d643dcee4338d34c966f209b) (added), [aaf4e2c7](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/aaf4e2c73b9c62f2c4c5466e7b0cdb1b8b3452c5) (removed) |
| `app/blueprints/student_bp/.gitkeep` | [63bd2838](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/63bd28382262d798d25cd9a2cd1ce42ab676643d) (added) |
| `app/static/.gitkeep` | [1bbd75db](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/1bbd75dbd7bf464b7654469a9676da54a0589a16) (added) |
| `app/static/css/.gitkeep` | [f15f1d9c](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/f15f1d9ca352bd3a66f583df8e2cb2ecb9ed39f3) (added) |
| `app/static/js/.gitkeep` | [6be8f2fd](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/6be8f2fd394f731a08623dd821274e302241efd9) (added) |
| `app/templates/admin/.gitkeep` | [e798c301](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e798c301ce71faa8b8ba4ccefd7b30e6a5c29db4) (added) |
| `app/templates/student/.gitkeep` | [111df7f6](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/111df7f6c712fc76b3e207b2c2a8b6bdff8e9611) (added) |
| `app/blueprints/admin_bp/__init__.py` | [30aa9070](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/30aa9070bf325b4c2e86e1a70330c70ecb23e321) (added) |
| `app/blueprints/admin_bp/users.py` | [30aa9070](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/30aa9070bf325b4c2e86e1a70330c70ecb23e321) (added) |
| `app/blueprints/student_bp/__init__.py` | [72ca2e58](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/72ca2e58bd5828afbe725ecafaa539f4d7225d18) (added) |
| `app/blueprints/__init__.py` | [e2243530](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e2243530def07a082cbde8a6bd48723048d73fde) (added) |
| `app/blueprints/auth_bp.py` | [e2243530](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e2243530def07a082cbde8a6bd48723048d73fde) (added) |
| `app/core/__init__.py` | [f0d4cfcf](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/f0d4cfcf58b1e498f987876cd6b2713a63efb5d4) (added) |
| `app/core/db_singleton.py` | [f0d4cfcf](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/f0d4cfcf58b1e498f987876cd6b2713a63efb5d4) (added) |
| `app/models/__init__.py` | [197a35a0](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/197a35a07e78f039968ab73c645add98fc973b67) (added) |
| `app/models/user.py` | [197a35a0](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/197a35a07e78f039968ab73c645add98fc973b67) (added) |
| `app/models/user_session.py` | [197a35a0](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/197a35a07e78f039968ab73c645add98fc973b67) (added) |
| `app/repositories/__init__.py` | [a14eaf58](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/a14eaf58ed27a933fcb04898b83ba8e58403b565) (added) |
| `app/repositories/base_repository.py` | [a14eaf58](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/a14eaf58ed27a933fcb04898b83ba8e58403b565) (added) |
| `app/repositories/repository_factory.py` | [a14eaf58](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/a14eaf58ed27a933fcb04898b83ba8e58403b565) (added) |
| `app/repositories/user_repository.py` | [a14eaf58](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/a14eaf58ed27a933fcb04898b83ba8e58403b565) (added) |
| `app/seeds/__init__.py` | [2ca17554](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/2ca1755442a8de6d618ea3e31525bd356554b0d7) (added) |
| `app/seeds/seed_users.py` | [2ca17554](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/2ca1755442a8de6d618ea3e31525bd356554b0d7) (added) |
| `app/services/__init__.py` | [434c937b](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/434c937b2ac9ccffc271ec598d972cbc949e184b) (added) |
| `app/services/auth_service.py` | [434c937b](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/434c937b2ac9ccffc271ec598d972cbc949e184b) (added) |
| `app/services/user_service.py` | [434c937b](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/434c937b2ac9ccffc271ec598d972cbc949e184b) (added) |
| `app/static/css/style.css` | [20da7649](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/20da7649ea0c9c698adda9ebc72e146600795efe) (added) |
| `app/static/js/app.js` | [7fcf77f2](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/7fcf77f21010bf8c17f6bbd64672e4d18ab91eca) (added) |
| `app/static/js/register_form.js` | [7fcf77f2](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/7fcf77f21010bf8c17f6bbd64672e4d18ab91eca) (added) |
| `app/templates/admin/user_form.html` | [18ea285a](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/18ea285a03e576e23f5884c4d1d136e4f0965fe9) (added) |
| `app/templates/admin/users.html` | [18ea285a](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/18ea285a03e576e23f5884c4d1d136e4f0965fe9) (added) |
| `app/templates/_macros.html` | [58dfe8aa](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/58dfe8aa91d54a1ec8b6c459d102b72e8950bb0e) (added) |
| `app/templates/_sidebar.html` | [58dfe8aa](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/58dfe8aa91d54a1ec8b6c459d102b72e8950bb0e) (added) |
| `app/templates/base.html` | [58dfe8aa](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/58dfe8aa91d54a1ec8b6c459d102b72e8950bb0e) (added) |
| `app/templates/error.html` | [58dfe8aa](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/58dfe8aa91d54a1ec8b6c459d102b72e8950bb0e) (added) |
| `app/templates/login.html` | [58dfe8aa](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/58dfe8aa91d54a1ec8b6c459d102b72e8950bb0e) (added) |
| `app/templates/register.html` | [58dfe8aa](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/58dfe8aa91d54a1ec8b6c459d102b72e8950bb0e) (added) |
| `app/utils/__init__.py` | [9e51f274](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/9e51f274c3050869a30d766aa2e24770059f6cd7) (added) |
| `app/utils/decorators.py` | [9e51f274](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/9e51f274c3050869a30d766aa2e24770059f6cd7) (added) |
| `app/utils/errors.py` | [9e51f274](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/9e51f274c3050869a30d766aa2e24770059f6cd7) (added) |
| `app/utils/helpers.py` | [9e51f274](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/9e51f274c3050869a30d766aa2e24770059f6cd7) (added) |
| `app/__init__.py` | [16a42e83](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/16a42e83d58880c66890ecfd0ff5fdd4dd6c7a4f) (added) |
| `app/extensions.py` | [16a42e83](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/16a42e83d58880c66890ecfd0ff5fdd4dd6c7a4f) (added) |
| `tests/__init__.py` | [d409d791](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/d409d79141c460a3089467013eb42d1f62bb50dd) (added) |
| `tests/conftest.py` | [d409d791](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/d409d79141c460a3089467013eb42d1f62bb50dd) (added) |
| `tests/test_auth.py` | [d409d791](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/d409d79141c460a3089467013eb42d1f62bb50dd) (added) |
| `tests/test_factory.py` | [d409d791](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/d409d79141c460a3089467013eb42d1f62bb50dd) (added) |
| `tests/test_singleton.py` | [d409d791](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/d409d79141c460a3089467013eb42d1f62bb50dd) (added) |
| `tests/test_ui.py` | [d409d791](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/d409d79141c460a3089467013eb42d1f62bb50dd) (added) |
| `tests/test_users.py` | [d409d791](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/d409d79141c460a3089467013eb42d1f62bb50dd) (added) |
| `README.md` | [e167a311](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e167a3116cd025ff9d72a3d206f04c736a6a72ef) (modified) |
| `config.py` | [e167a311](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e167a3116cd025ff9d72a3d206f04c736a6a72ef) (added) |
| `pytest.ini` | [e167a311](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e167a3116cd025ff9d72a3d206f04c736a6a72ef) (added) |
| `requirements-dev.txt` | [e167a311](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e167a3116cd025ff9d72a3d206f04c736a6a72ef) (added) |
| `requirements.txt` | [e167a311](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e167a3116cd025ff9d72a3d206f04c736a6a72ef) (added) |
| `run.py` | [e167a311](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e167a3116cd025ff9d72a3d206f04c736a6a72ef) (added) |

## 2. Karen — courses, content and announcements

FR-05–FR-09 and announcements (FR-20); guide pp. 18–23.

Account in GitHub evidence: `s-karenragi-cmyk`. Historical changed-file entries: 37.

| File in commit history | Observed commit(s) and status |
|---|---|
| `app/blueprints/announcement_bp.py` | [002f6a1b](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/002f6a1be3ff98134346180954971735f7e3b291) (added) |
| `app/blueprints/admin_bp/content.py` | [f2995609](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/f29956092b2004f955670d84b1d877b648f7deba) (added) |
| `app/blueprints/admin_bp/courses.py` | [f2995609](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/f29956092b2004f955670d84b1d877b648f7deba) (added) |
| `app/blueprints/student_bp/content.py` | [97488cf0](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/97488cf06e3e20b3675639c0e76a835c098a18f9) (added) |
| `app/blueprints/student_bp/courses.py` | [97488cf0](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/97488cf06e3e20b3675639c0e76a835c098a18f9) (added) |
| `app/models/announcement.py` | [33b8aa1a](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/33b8aa1a1e56daa2fbaf2bf0695d3201d122fcc8) (added) |
| `app/models/chapter.py` | [33b8aa1a](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/33b8aa1a1e56daa2fbaf2bf0695d3201d122fcc8) (added) |
| `app/models/course.py` | [33b8aa1a](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/33b8aa1a1e56daa2fbaf2bf0695d3201d122fcc8) (added) |
| `app/models/learning_resource.py` | [33b8aa1a](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/33b8aa1a1e56daa2fbaf2bf0695d3201d122fcc8) (added) |
| `app/models/topic.py` | [33b8aa1a](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/33b8aa1a1e56daa2fbaf2bf0695d3201d122fcc8) (added) |
| `app/repositories/announcement_repository.py` | [7ebd76eb](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/7ebd76ebbfecefbc01e3569e7763e63dce60e3e4) (added) |
| `app/repositories/content_repository.py` | [7ebd76eb](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/7ebd76ebbfecefbc01e3569e7763e63dce60e3e4) (added) |
| `app/repositories/course_repository.py` | [7ebd76eb](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/7ebd76ebbfecefbc01e3569e7763e63dce60e3e4) (added) |
| `app/seeds/seed_announcements.py` | [e280f4de](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e280f4de7b26cdfd8466d228b5cc4ec8cd1bc9d1) (added) |
| `app/seeds/seed_content.py` | [e280f4de](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e280f4de7b26cdfd8466d228b5cc4ec8cd1bc9d1) (added) |
| `app/seeds/seed_courses.py` | [e280f4de](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e280f4de7b26cdfd8466d228b5cc4ec8cd1bc9d1) (added) |
| `app/templates/admin/announcement_form.html` | [ee470a2e](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/ee470a2e5b6c08d240e7d829b0d611b97a8c4c39) (added) |
| `app/templates/admin/chapter_form.html` | [ee470a2e](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/ee470a2e5b6c08d240e7d829b0d611b97a8c4c39) (added) |
| `app/templates/admin/content_manage.html` | [ee470a2e](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/ee470a2e5b6c08d240e7d829b0d611b97a8c4c39) (added) |
| `app/templates/admin/course_form.html` | [ee470a2e](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/ee470a2e5b6c08d240e7d829b0d611b97a8c4c39) (added) |
| `app/templates/admin/courses.html` | [ee470a2e](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/ee470a2e5b6c08d240e7d829b0d611b97a8c4c39) (added) |
| `app/templates/admin/resource_form.html` | [ee470a2e](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/ee470a2e5b6c08d240e7d829b0d611b97a8c4c39) (added) |
| `app/templates/admin/topic_form.html` | [ee470a2e](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/ee470a2e5b6c08d240e7d829b0d611b97a8c4c39) (added) |
| `app/services/announcement_service.py` | [00db499d](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/00db499d53a3c6efac4b5b823625b2fc4e418933) (added) |
| `app/services/content_service.py` | [00db499d](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/00db499d53a3c6efac4b5b823625b2fc4e418933) (added) |
| `app/services/course_service.py` | [00db499d](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/00db499d53a3c6efac4b5b823625b2fc4e418933) (added) |
| `app/templates/student/course_view.html` | [04dbb0aa](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/04dbb0aa5f3c58a8488bdeed4182c2df4d66b18e) (added) |
| `app/templates/student/courses.html` | [04dbb0aa](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/04dbb0aa5f3c58a8488bdeed4182c2df4d66b18e) (added) |
| `app/templates/student/topic_view.html` | [04dbb0aa](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/04dbb0aa5f3c58a8488bdeed4182c2df4d66b18e) (added) |
| `app/templates/announcements.html` | [887186e3](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/887186e36ef8f331fe393be8369697e6fc540236) (added) |
| `tests/test_announcements.py` | [453a2ecc](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/453a2ecc92caf1146137815a446b196e4ce0cbb2) (added) |
| `tests/test_content.py` | [453a2ecc](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/453a2ecc92caf1146137815a446b196e4ce0cbb2) (added) |
| `tests/test_controllers.py` | [453a2ecc](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/453a2ecc92caf1146137815a446b196e4ce0cbb2) (added) |
| `tests/test_courses.py` | [453a2ecc](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/453a2ecc92caf1146137815a446b196e4ce0cbb2) (added) |
| `tests/test_error_handling.py` | [453a2ecc](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/453a2ecc92caf1146137815a446b196e4ce0cbb2) (added) |
| `tests/test_integration_users.py` | [453a2ecc](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/453a2ecc92caf1146137815a446b196e4ce0cbb2) (added) |
| `tests/test_repositories.py` | [453a2ecc](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/453a2ecc92caf1146137815a446b196e4ce0cbb2) (added) |

## 3. Omar Abdo — question bank and quizzes

FR-10–FR-14; question models, quiz builder, schema and tests; guide pp. 24–29.

Account in GitHub evidence: `omarabodouswd-del`. Historical changed-file entries: 23.

| File in commit history | Observed commit(s) and status |
|---|---|
| `README.md` | [4d7e6f73](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/4d7e6f739fd9b26f5a1544563b191865ab1ea318) (modified) |
| `app/blueprints/admin_bp/questions.py` | [002f1824](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/002f18246dead0703a28ff832be5f1632af32847) (added) |
| `app/blueprints/quiz_bp.py` | [1d8cf8c7](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/1d8cf8c79552502c45cd08ef1fa8a470d51298dd) (added) |
| `app/models/question.py` | [64b17ef5](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/64b17ef50c11263daacbcaf0978c97adeec0d741) (added) |
| `app/models/question_option.py` | [64b17ef5](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/64b17ef50c11263daacbcaf0978c97adeec0d741) (added) |
| `app/models/quiz.py` | [64b17ef5](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/64b17ef50c11263daacbcaf0978c97adeec0d741) (added) |
| `app/models/quiz_question.py` | [64b17ef5](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/64b17ef50c11263daacbcaf0978c97adeec0d741) (added) |
| `app/repositories/question_repository.py` | [e214acf5](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e214acf5a5276ffd87940d8d8d8d9e0eed3aa545) (added) |
| `app/repositories/quiz_repository.py` | [e214acf5](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e214acf5a5276ffd87940d8d8d8d9e0eed3aa545) (added) |
| `app/seeds/seed_questions.py` | [a5999c07](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/a5999c0737f027c1f0b2db90a1f8909af35cf227) (added) |
| `app/seeds/seed_quizzes.py` | [a5999c07](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/a5999c0737f027c1f0b2db90a1f8909af35cf227) (added) |
| `app/services/question_service.py` | [e0f4abeb](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e0f4abeb0dadc860aed23b8056514d9a430d3136) (added) |
| `app/services/quiz_service.py` | [e0f4abeb](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e0f4abeb0dadc860aed23b8056514d9a430d3136) (added) |
| `app/static/js/question_form.js` | [0d259a09](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/0d259a09c2c1ad03d816fb92e7a2115ac71d391c) (added) |
| `app/templates/admin/question_bank.html` | [421b4792](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/421b4792262b1ff686541f8af890f8f0a9070922) (added) |
| `app/templates/admin/question_form.html` | [421b4792](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/421b4792262b1ff686541f8af890f8f0a9070922) (added) |
| `app/templates/admin/quiz_builder.html` | [421b4792](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/421b4792262b1ff686541f8af890f8f0a9070922) (added) |
| `app/templates/admin/quizzes.html` | [421b4792](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/421b4792262b1ff686541f8af890f8f0a9070922) (added) |
| `app/templates/student/quizzes.html` | [86ce45d4](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/86ce45d47a8ea4e7970b68d75d7d9ae0d6e75252) (added) |
| `database/schema.sql` | [38351bb0](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/38351bb005bbde3889ace500591f60d969e3cb08) (added) |
| `tests/test_models.py` | [e1c9c6a0](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e1c9c6a08ee6f421a5a536d6a588f3e28947818c) (added) |
| `tests/test_questions.py` | [e1c9c6a0](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e1c9c6a08ee6f421a5a536d6a588f3e28947818c) (added) |
| `tests/test_quizzes.py` | [e1c9c6a0](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e1c9c6a08ee6f421a5a536d6a588f3e28947818c) (added) |

## 4. Shaimaa — attempts, grading and results

FR-15–FR-20 results; attempts, timing, dashboards, grading, seed scripts and tests; guide pp. 30–35.

Account in GitHub evidence: `s-alshimaaabdelrhman-oss`. Historical changed-file entries: 24.

| File in commit history | Observed commit(s) and status |
|---|---|
| `seed.py` | [8d74268c](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/8d74268c3c386ee193e84321bace2791e35c4962) (added) |
| `show_data.py` | [8d74268c](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/8d74268c3c386ee193e84321bace2791e35c4962) (added) |
| `app/blueprints/admin_bp/dashboard.py` | [979fc382](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/979fc3820ba58e6a2403ac1a36a0e9d19ec11d82) (added) |
| `app/blueprints/student_bp/dashboard.py` | [d6f1ecb6](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/d6f1ecb6e08bc0c5fbb6d8dec388879e142b2d8c) (added) |
| `app/blueprints/attempt_bp.py` | [c001f23d](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/c001f23d96c289ff900780ecd6fe230516134e0a) (added) |
| `app/blueprints/result_bp.py` | [c001f23d](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/c001f23d96c289ff900780ecd6fe230516134e0a) (added) |
| `app/models/quiz_attempt.py` | [d4a8f5a2](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/d4a8f5a2d9080bd7605476c7049995e5a54f239e) (added) |
| `app/models/student_answer.py` | [d4a8f5a2](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/d4a8f5a2d9080bd7605476c7049995e5a54f239e) (added) |
| `app/repositories/attempt_repository.py` | [e33de3c1](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e33de3c144fa156ed411f5690ca5fe2bd6d557e5) (added) |
| `app/seeds/seed_attempts.py` | [a3006f87](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/a3006f87649fbb4805eceabce0903824fcce979b) (added) |
| `app/services/attempt_service.py` | [7a30ac90](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/7a30ac902899506c0e3e2b54c2fba71871926a82) (added) |
| `app/services/grading_service.py` | [7a30ac90](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/7a30ac902899506c0e3e2b54c2fba71871926a82) (added) |
| `app/static/js/quiz_timer.js` | [e38622dd](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/e38622dd0703a47e01bcc4095d78958e7d36554e) (added) |
| `app/templates/admin/dashboard.html` | [862e79e6](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/862e79e6b7badd7c5ad326e04280bea908577981) (added) |
| `app/templates/admin/results.html` | [862e79e6](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/862e79e6b7badd7c5ad326e04280bea908577981) (added) |
| `app/templates/student/dashboard.html` | [b3312c12](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/b3312c12b4888c02f23e7c44d09d90473ed3a988) (added) |
| `app/templates/student/quiz_attempt.html` | [b3312c12](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/b3312c12b4888c02f23e7c44d09d90473ed3a988) (added) |
| `app/templates/student/result_detail.html` | [b3312c12](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/b3312c12b4888c02f23e7c44d09d90473ed3a988) (added) |
| `app/templates/student/results.html` | [b3312c12](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/b3312c12b4888c02f23e7c44d09d90473ed3a988) (added) |
| `tests/helpers.py` | [4cf1ef1a](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/4cf1ef1a63e9434f94d3aff513818352d18d6957) (added) |
| `tests/test_attempts.py` | [4cf1ef1a](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/4cf1ef1a63e9434f94d3aff513818352d18d6957) (added) |
| `tests/test_hold.py` | [4cf1ef1a](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/4cf1ef1a63e9434f94d3aff513818352d18d6957) (added) |
| `tests/test_results.py` | [4cf1ef1a](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/4cf1ef1a63e9434f94d3aff513818352d18d6957) (added) |
| `tests/test_seed.py` | [4cf1ef1a](https://github.com/Eng-OmarAli-146/CSAI203-Project/commit/4cf1ef1a63e9434f94d3aff513818352d18d6957) (added) |

## New work and next steps

- Keep original assignments intact. Record new implementation, testing, deployment and documentation work as **unassigned / awaiting team acceptance** until members confirm actual participation.
- New working files currently include `tests/test_core_nfr_evidence.py`, `scripts/benchmark_core.py` and `docs/evidence/local_latency.json`; they were generated during this session, not personally attributed to a team member.
- Verify complete member IDs, representative contact, permitted AI use, actual responsibilities and submission records with the team before producing an official workload document. Do not invent percentages or imply authorship from account activity alone.
