# M6 review pack (NOT a result)

M6 (AC-16 trace) is performed by a named member of our team, so this file records no result and the
M6 row of the results table stays empty. The Part 3 agent only prepared the material, from the
deployed service on 2026-12-13, version 83071fc.

For the person who performs M6:
1. Read `../m3/demo-path-s.txt` and `../m3/demo-path-n.txt`. Each path keeps one event id at every
   step: path S `evt-3bd56fb168534addbf068b0a8ccae667`, path N `evt-7f6ea2e4e8484676a2b490639d47d743`.
2. Review the path-S report: `../m3/path-s-report.json` and `../m3/path-s-report.pdf`.
3. Confirm path N shows no deadline (`deadline_utc` null at N4), no reminder 16 days later (N4), and a
   refused submission (409 NOT_SUBMITTABLE at N6).
4. Write your name, the date, `83071fc` and `docs/evidence/2026-12-13-83071fc/m6/` in the M6 row, and
   pass or fail. The window for these demo runs is in `docs/evidence/bookings.md`.
