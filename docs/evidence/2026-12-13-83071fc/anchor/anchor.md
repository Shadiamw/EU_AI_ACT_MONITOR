# ANCHOR (REQ-06): the external chain head

Performed by an AI agent, 2026-12-13, read only (no workflow was started).

- `83071fc` reached main through pull request 22 (merge `ff567f5`, 2026-12-11 22:32:52 UTC).
- Scheduled runs of Chain head since the merge of pull request 20 into `phase6-integration`
  (2026-12-11 01:55:32 UTC) (`gh run list --workflow chain-head.yml`):
  - 2026-12-11 19:49:53 UTC, **failure**, https://github.com/Shadiamw/EU_AI_ACT_MONITOR/actions/runs/48862330594
  - 2026-12-12 18:31:55 UTC, success, https://github.com/Shadiamw/EU_AI_ACT_MONITOR/actions/runs/49010509433
- The first of these ran before `83071fc` reached main, and it failed. The cause was not read
  to a conclusion here; the log shows the job's input checks and checkout and no single error line
  was isolated.
- `heads.jsonl` on `chain-heads` gained, from the second run, one `series_restart` line
  (`old_reset_count` 0, `new_reset_count` 200, `taken_at` 2026-12-12T18:32:08Z) followed by one head
  line (`app_version` 83071fc). Copied in `heads-lines-added-2026-12-12.jsonl`.
- Booked windows: `docs/evidence/bookings.md` recorded none before 2026-12-13, so no booked window
  covers the resets behind that restart. Recorded only; it does not change the result.

Reading applied: on 2026-12-13 the user decided that the run to read is the first GREEN scheduled
run after the merge, not the first scheduled run. That is the run of 2026-12-12 18:31:55 UTC
(49010509433), which is green and whose `heads.jsonl` lines are a `series_restart` line followed by a
head line. The earlier scheduled run of 2026-12-11 failed and is listed above; it is not hidden by
this reading.

Result: **pass** under that reading (the first green run is green and the file gained a restart
line). Under the stricter reading, "the first scheduled run after the merge", it is also pass: run
48862330594 ran main at `767d657`, which lacks `83071fc`, and the first scheduled run with it,
49010509433, is green.
