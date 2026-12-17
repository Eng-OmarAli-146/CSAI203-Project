# NFR evidence update — review, not acceptance certification

This update supersedes stale evidence status in `NFR_EVIDENCE_REVIEW.md` where it says Docker was never run or no participant feedback existed. It preserves the distinction between screenshot evidence, representative-reported observations and measured acceptance. The representative has decided not to perform further NFR measurement at this time; the gaps below remain unverified rather than passed. Numerical SRS targets are proposed and require team/instructor agreement. The original SRS PDFs were not changed.

| NFR | Evidence | Acceptance status |
|---|---|---|
| NFR-01 Performance | A 30-sample per-operation sequential Flask test-client probe (no network) is recorded in `docs/evidence/local_latency.json`. The representative reports seven people used the application simultaneously and it worked well; duration, hardware/network, request counts, failures and response times were not recorded. | **Not measured against the target** of at least 95% of common requests within two seconds under agreed normal load. No performance pass is claimed. |
| NFR-02 Security | Focused tests cover CSRF, role denial and attempt ownership; a supplied screenshot shows a signed-in Student receiving a 403 after being asked to open the admin users page, although the screenshot does not show its URL. The representative reports another student could not view someone else's result. | **Partial**. These cases do not exhaust all protected endpoints and authorization scenarios. |
| NFR-03 Reliability | Automated file-backed test reopens one submitted attempt in a fresh app. The representative reports that a test course, a PDF, and a completed quiz attempt/result remained accessible after a new Docker container used the same volume. | **Partial**. These are selected examples, not proof of 100% of submissions across all failure/reload scenarios. Backups and crash/recovery were not verified. |
| NFR-04 Usability | Representative says 30 people tried the application fully and reported it worked well. | **Not established against the SRS target** of 90% of representative participants completing agreed tasks unaided: individual records, unaided completion count and representativeness are not available. Do not infer a 30/30 unaided result. |
| NFR-05 Data integrity | The foreign-key rollback test, schema-alignment test and selected attempt/answer tests passed locally. Representative reports that a quiz was graded and its result persisted through container replacement. | **Partial**. More constraints, invalid-input scenarios, migrations and concurrency cases remain to review. |

## Test provenance

- User-provided Windows screenshot for snapshot `1e08005`: **191 passed in 113.36 seconds**. Windows Python 3.14 was shown in an earlier screenshot; this is the reported local environment, not the Python 3.11 CI environment. No coverage value was shown in that screenshot.
- Prior Linux local suite: 191 passed; controller and repository combined statement coverage 91%, 769 statements / 68 missed. This is not total application or branch coverage.
- User screenshots show Docker image build and container startup; persistence and quiz workflow outcomes are the representative's report. Docker, HTTPS and recovery conditions must be recorded as actually performed, not inferred from CI build.
- `docs/USER_MANUAL_TEST_EVIDENCE.md` records the reported manual checks and uncertainties. No results have been fabricated.

## Completion actions

Agree a representative workload and measure actual HTTP response latency and error counts for login, course browsing and quiz list. Document host/network, duration, concurrent sessions, sample counts and how the 95th percentile is calculated. Separately confirm the actual number of participants completing the agreed tasks without help, selection, consent and denominator. Conduct remaining authorization and integrity tests against the agreed acceptance plan. HTTPS is recommended by the SRS for deployed environments; backup/restore is an operational recommendation, not claimed as a separately stated course-mandated test.
