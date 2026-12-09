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

## Status and the merge rule

Row A8 is proposed by us and not agreed by the other team. No reply had been received from the
other team as of 9 December 2026. Part 1 Rule 7, pull request 11, was merged into our integration
branch, `phase6-integration`, on 9 December 2026. It reaches main only after the end of
Wednesday 9 December 2026, Eastern time, and only if the other team has not objected. If they
object, it is removed by reverting commit 566a910 before the merge into main.
