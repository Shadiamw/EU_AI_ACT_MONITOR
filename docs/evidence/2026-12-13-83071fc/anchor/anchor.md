# ANCHOR (REQ-06): the external chain head

Performed by an AI agent, 2026-12-13, read only (no workflow was started).

- The merge into main the user approved: `83071fc`, 2026-12-11 01:55:32 UTC.
- Scheduled runs of Chain head since then (`gh run list --workflow chain-head.yml`):
  - 2026-12-11 19:49:53 UTC, **failure**, https://github.com/Shadiamw/EU_AI_ACT_MONITOR/actions/runs/48862330594
  - 2026-12-12 18:31:55 UTC, success, https://github.com/Shadiamw/EU_AI_ACT_MONITOR/actions/runs/49010509433
- The first scheduled run after the merge is the first one, and it failed. The cause was not read
  to a conclusion here; the log shows the job's input checks and checkout and no single error line
  was isolated.
- `heads.jsonl` on `chain-heads` gained, from the second run, one `series_restart` line
  (`old_reset_count` 0, `new_reset_count` 200, `taken_at` 2026-12-12T18:32:08Z) followed by one head
  line (`app_version` 83071fc). Copied in `heads-lines-added-2026-12-12.jsonl`.
- Booked windows: `docs/evidence/bookings.md` recorded none before 2026-12-13, so no booked window
  covers the resets behind that restart. Recorded only; it does not change the result.

Result: **fail**, by the rule "the first scheduled run after the merge is green and the file gained a
restart line". The restart line exists and a later run is green. If the team means the first green
run, or a different approved merge, the result changes; that is the user's decision.
