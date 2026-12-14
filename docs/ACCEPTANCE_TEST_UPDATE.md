# Focused acceptance evidence — review only

This record does not certify the system, replace independent acceptance, or authorize direct submission of AI-generated material contrary to course rules. Original SRS and design PDFs remain unchanged.

## New checks

`tests/test_attempt_ownership_evidence.py` runs five test cases. A student creates an in-progress quiz attempt; another authenticated student attempts to open, save, hold, or submit that attempt. Each returns HTTP 404, and the test checks that status, hold state, deadline, score and answers were not changed. A fifth test submits a mixture of valid and invalid question IDs and verifies that the save is rejected without partially writing answers. Fixtures disable CSRF; these specific tests do not show behavior with CSRF enabled or cover all endpoints.

In the local Python 3.11.2 environment, all five focused cases passed. The complete suite completed with **191 passed in 89.48 seconds**; coverage for blueprints and repositories combined was **91% (769 statements, 68 missed)**. This coverage is not the whole application, and neither these tests nor their success proves all security or FR acceptance criteria.

## Outstanding

See `docs/VERIFICATION_UPDATE.md` and `docs/MANUAL_VERIFICATION_CHECKLIST.md` for the remaining real container/restart/HTTPS, usability and normal-load tests, the complete feature and concurrency review, team-authored reports and diagrams, confirmed identities and contributions, and final package/Moodle/TA/demo actions. In particular, concurrent save, submit and hold remain insufficiently tested; request-triggered expiry and indefinite hold behavior require team/instructor policy review. No fabricated acceptance, attribution or historical Moodle result is claimed.
