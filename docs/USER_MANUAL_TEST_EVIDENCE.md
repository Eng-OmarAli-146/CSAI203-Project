# User-reported manual test evidence

Record created from the project representative's statements and screenshots in the conversation. Unless noted, these results are reported by the user, not independently reproduced by this reviewer. The user states they have tested the whole program and it works. This is a general manual assessment, not a scenario-by-scenario test log or proof that all acceptance criteria were measured.

## Results reported and/or shown

| Check | Recorded result and limitation |
|---|---|
| Automated tests | User screenshot shows **191 passed in 113.36 seconds** on Windows for the downloaded `1e08005` project snapshot. Earlier screenshot showed Windows Python 3.14. No coverage measurement was shown in that run. |
| Docker | User screenshots show successful image build and a running container. User reports a test course and uploaded PDF remained accessible to a student after a new container was started with the same data volume. |
| Quiz persistence | User reports creating a quiz, answering it as a student, seeing it graded, and finding the attempt and result still working after another container was started with the same volume. |
| Student authorization | User screenshot shows a signed-in student receiving 403 on a protected page after being asked to open the admin users page. Screenshot does not show the URL. User separately reports that another student was denied access to a student's result. |
| Automatic submission | User reports the quiz was automatically submitted and graded on timeout and the result was displayed. |
| Hold/resume | User reports the tested hold/resume flow worked after being asked to check saved answers and paused time. The exact timing was not recorded. |
| Result release | User reports the tested hidden-result and admin-release flow worked. |
| Entire application | Representative reports having manually tested the whole application and that it works. Individual step-by-step results and coverage of all FR scenarios were not provided. The separately suggested attempted-question-edit scenario was not individually confirmed in the conversation. |
| Usability feedback | Representative says 30 people tried the complete application and reported it was good. The number completing each core task **without assistance**, participant selection, timings, and study records were not supplied. Do not calculate or claim a 90% acceptance result from this report. |
| Concurrent use | Representative says seven people tried the application at the same time and it worked well. Duration, request counts, measured latencies, failures and agreed normal workload were not provided. This does not establish the numerical performance criterion. |

## Remaining verification / submission boundaries

Measured performance acceptance, documented unaided usability completion, and full security/integrity acceptance remain unverified. HTTPS deployment and backup/restore were not tested here; the original course document's explicit requirements and team SRS should be distinguished from recommended operational checks. The user's manual report is not evidence of a Moodle submission, final report approval, team member authorship, or exact final archive contents. Original uploaded SRS documents must not be edited. Team and instructor must determine whether assistance and submitted materials comply with course rules.
