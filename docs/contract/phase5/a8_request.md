# Row A8 request record

What the team sent the other team about contract row A8, and what followed, as far as it was
supplied. This file records the messages. Nothing in this repository sends anything.

## The request of 30 November 2026

- **Sent by:** Aayush Singh, on **Monday 30 November 2026 at 6:29 PM Eastern time**, as a
  **new message**, not as a reply to the 22 November 2026 thread ([agreement.md](agreement.md)).
- **To:** Aryan Dhillon, Ethan Bar, Shenghong Zhou and Alex Nicholas Ferreira.
- **Subject:** "Phase 5 contract". The Final Cycle Implementation Specification gives the subject
  as "Phase 5 contract: three items to approve, a test window and one question". That is not the
  subject that was sent.
- **What it asked about:** contract row A8 ([delta.md](delta.md)), **Q-4**, **Q-5**, two or
  three time slots for the AC-16 trace, and the 190 resets between 22 November 2026 at 23:24 UTC
  and 23 November 2026 at 13:10 UTC.
- **Not supplied:** the exact text as sent.

The Final Cycle Implementation Specification, Part 4 Rule 3, gives a different subject line and
describes the points in its own words; that description is not a record of the message. The
notification of 7 December 2026 repeats a row A8 text under the words "As we wrote"; it is quoted
in [agreement.md](agreement.md).

## What followed

- **No reply** from the other team by 7 December 2026.
- **7 December 2026: a notification and a correction.** Aayush Singh sent the same four people
  a notification, subject "Pod H contract decisions", and a correction as a reply on the same
  thread, subject "Re: Pod H contract decisions". Their send times were not supplied. Both are
  quoted in [agreement.md](agreement.md), section "Our messages of 7 December 2026". The
  correction says that the built Rule 7 differs from the A8 text in one
  case: a report read returns 500 INTERNAL_ERROR and stores nothing if the view cannot be
  recorded, and concurrent reads wait on the ledger lock. It also says that a first read adds
  REPORT_ASSEMBLED then EVENT_VIEWED.
- **7 December 2026: a third message.** A separate message went to the same four people about
  the Phase 5 autograder result. It is not part of the contract record and is not quoted here or
  in agreement.md.
- **9 December 2026: Rule 7 merged into our integration branch.** Pull request 11, Part 1
  Rule 7, which builds row A8 in commit 566a910, was merged into `phase6-integration` at
  1:03 PM Eastern time. No reply had been received from the other team as of 9 December 2026.
- **10 December 2026: no reply by 2:12 PM Eastern; A8 kept.** The deadline, the end of
  Wednesday 9 December 2026, Eastern time, passed with no objection received. The team decided
  on 10 December 2026 to keep row A8.

## Status and the merge rule

Row A8 is proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026. The deadline was the end of Wednesday 9 December 2026, Eastern time, and no reply from the other team had been received by 2:12 PM Eastern on 10 December 2026. Rule 7, commit 566a910, was merged into `phase6-integration` on 9 December 2026 through pull request 11, and into main on 11 December 2026 (pull request 22); it is live on a deployment from its first redeploy of main after that merge. A deployment built before that merge, such as the one logged by Chain head run 18, appends nothing on a report read.

**Effects on a cross-team tester.** Taken from the code and the tests on `phase6-integration`;
where an effect could not be confirmed from a test, this says so.

- **Ledger entries grow with each successful report read.** Each successful
  `GET /v1/events/{event_id}/report`, in JSON or PDF, and each successful
  `GET /v1/reports/{report_id}` appends one EVENT_VIEWED. The first read after a disposition
  appends REPORT_ASSEMBLED and then EVENT_VIEWED, in one transaction. Code:
  `app/api/report_routes.py`, which calls `audit.record_view`. Tests:
  `test_each_successful_report_read_appends_one_event_viewed`,
  `test_the_first_read_appends_event_viewed_after_report_assembled` and
  `test_a_read_by_id_appends_one_event_viewed_for_its_event` in `tests/reports/test_report_api.py`.
- **The actor recorded.** The entry's `actor_id` is the actor of the key that made the read, its
  subject is the event, for a read by report id the report's event, and its payload is empty.
  Code: `audit.record_view` in `app/audit.py`. The same tests expect the reviewer key's actor,
  `rev-1`, and an empty payload.
- **A VIEWER reading a report.** Both report routes are REVIEWER only, so a VIEWER key gets 403
  and nothing is appended. A VIEWER may list a report's versions with
  `GET /v1/events/{event_id}/reports`, which appends nothing. Tests:
  `test_ac14_the_reviewer_gets_the_report_and_others_are_denied`,
  `test_a_refused_report_read_appends_nothing` and `test_the_report_listing_appends_nothing`.
- **What appends nothing.** Report listings, event lists, the ledger export and refused reads,
  that is 400, 401, 403, 404, 409 and 410, append nothing. Tests:
  `test_the_report_listing_appends_nothing` and `test_a_refused_report_read_appends_nothing` in
  `tests/reports/test_report_api.py`, `test_list_accepts_every_role_and_writes_nothing` in
  `tests/part1/test_events_api.py`, and `test_export_writes_nothing_and_its_rows_verify` in
  `tests/api/test_export_verify.py`.
- **A failed append.** If the view cannot be recorded, the read returns 500 INTERNAL_ERROR and
  stores nothing; on a first read the assembly is rolled back with it. Test:
  `test_the_first_read_appends_event_viewed_after_report_assembled`.
- **Waiting on the ledger lock.** The append takes the ledger's transaction-scoped advisory lock
  and holds it until the read commits (`app/ledger/service.py`), so concurrent reads wait on it.
  `fly.toml` and `docker-compose.yml` set `LOCK_TIMEOUT` to `5s`, and `app/errors.py` turns any
  unexpected error into 500 INTERNAL_ERROR, so a wait over 5 seconds becomes a 500. No test
  drives a lock timeout on a report read: this effect is confirmed from the configuration and the
  code, not from a test.
- **Live from main.** A8 was merged into phase6-integration on 9 December 2026 and into main on
  11 December 2026 (pull request 22); it is live on a deployment from its first redeploy of main
  after that merge. A deployment built before that merge, such as the one logged by Chain head run
  18, appends nothing on a report read. The version that
  Chain head run 18 logged on 9 December 2026, ea9ecb2, does not contain Rule 7: commit 566a910 is
  not in its history, so on that deployment a report read appends nothing.
