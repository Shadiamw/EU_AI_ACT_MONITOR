# M6 review (AC-16 trace): prepared by an AI agent, NOT the M6 result

M6 is performed by a named member of our team. This file is the review the Part 3 agent prepared from
the deployed service on 2026-12-13, version 83071fc, so that the named person can check it and adopt
it. Until a named person writes their name, a date and pass or fail in the M6 row of
`docs/manual_checks_phase5.md`, M6 is **not done** and the row stays empty.

Material: `../m3/demo-path-s.txt`, `../m3/demo-path-n.txt`, `../m3/path-s-report.json`,
`../m3/path-s-report.pdf`, `../m3/path-s-export.json`, `../m3/path-n-closure.json`,
`../m3/path-n-closure.pdf`. The demo is `tools/demo_phase5.py`; each path resets the deployment once,
so the path-S ledger export was saved before path N ran.

## Path S: one event id through every stage

Event `evt-3bd56fb168534addbf068b0a8ccae667`.

| Stage | Where | Same id |
| --- | --- | --- |
| Breach and flag | demo S2; ledger entry 3 `EVENT_FLAGGED` | yes |
| Report before a disposition refused | demo S3: 409 `NO_DISPOSITION` | yes |
| Review opened | demo S4: viewer sees FLAGGED, reviewer opens it, UNDER_REVIEW | yes |
| First disposition OTHER_SERIOUS | demo S5; entry 19 `DISPOSITION_RECORDED` | yes |
| Revision to DEATH by rev-2 | demo S6; entry 20 `DISPOSITION_REVISED` | yes |
| Report assembled | demo S7; entry 21 `REPORT_ASSEMBLED`, `rpt-3e9fef51250047edb355acf0cb77d755` | yes |
| Initial submission | demo S8: 201 `sub-2bdb4076...`, INITIAL by rev-1; entry 24 `REPORT_SUBMITTED` | yes |
| Trail and verify | demo S9: trail complete, both verifiers valid (25 entries); the saved export of 27 entries verifies | yes |

No stage can be skipped: S3 shows the report is refused before a disposition. The report's event block
carries the same id, and its deadline (2026-12-23T21:41:22Z) is the first assignment plus 10 days,
the DEATH tier, as the revision kept `assigned_at`.

## Path N: no deadline, no reminder, refused submission

Event `evt-7f6ea2e4e8484676a2b490639d47d743`.

- N3: NOT_SERIOUS without a rationale refused, 400 `RATIONALE_REQUIRED`.
- N4: with a rationale, 200 CLOSED, `deadline_utc` null; 16 days later no reminder.
- N5: closure report `rpt-a9dcb0e361f0408c8923741ee6bbcac8`, marked NOT FOR SUBMISSION (JSON and all 4
  PDF pages).
- N6: submission of the closure report refused, 409 `NOT_SUBMITTABLE`.
- N7: trail complete, no submission, both verifiers valid (26 entries). Path N's ledger was not saved
  (the demo's reset removes it), so its trail rests on the demo's own check.

## What this review does not cover

- It was not a person's review. The report PDF was read by the agent, not opened by a person.
- The path-N ledger export was not kept.
- M3 recorded two failures in the same reports (U1, U6); see `../m3/m3-u1-u8.md`. They concern the
  report's date format and the evidence hash, not the trace.

## For the named person

If you have checked the above against the files, write in the M6 row: your name, the date, `83071fc`,
`docs/evidence/2026-12-13-83071fc/m6/review.md`, and pass or fail. The agent's reading is pass for
every point in the table and the three path-N points.
