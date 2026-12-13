# Evidence folder (Phase 6 Part 3)

Dated evidence from Part 3 stage 2, from the M6 check performed by a named member of our
team, and from the deployer's checks goes here. Stage 1 (the tooling) writes no dated results.
As of 10 December 2026, stage 2 has not started and no booked window is recorded as open. Row A8
is proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026. The merge into main waits for the team's decision.

The deployer is Bhanu Adaveni. The deployment has been redeployed since main: run 18 of the
Chain head workflow (id 48355990732, 9 December 2026 at 16:59 UTC) logged `reset_count=200`
and `version=ea9ecb2`, and failed at its anchor step with `anchor: MISMATCH seq=3`, the same
failure as runs 3 to 17. Commit ea9ecb2 is not on main; `phase6-integration` carries the same
two route commits as patch-equivalent copies with new hashes
(`docs/phase6/pod_interface_decisions.md`).

Not yet named as of 10 December 2026: the host that runs stage 2, the public receiver host
that `tools/evidence_run.py --receiver-url` and checks M1 and M6 need, and the person who does
the real-browser half of check M2.

Folder names are `YYYY-MM-DD-<7-char version>`, matching `/healthz` `version`. Every file
that records a check performed by the Part 3 agent states that an AI agent performed it.
Keys never appear in this folder.

| Path | What it holds |
| --- | --- |
| `bookings.md` | Booked windows for any reset, clock advance or suite run (Part 3 Rule 8). |
| `article_check.md` | Part 4's article check. Part 3 reads it for the ARTICLES row. |
| `<date>-<version>/` | One stage 2 run: `/healthz`, demo output, acceptance output and JUnit, start and end times. |
| `<date>-<version>/m1/` … `m5/` | Screenshots, receiver logs, exports and helper output for that check. |
| `migration_0011/` | Local evidence of 10 December 2026, not of the deployment: `tools/m7_grants.sql` before and after migration 0011, the existing-data run (upgrade, downgrade, upgrade, with the data unchanged), and the rolled-back ledger check (`rollback_run.txt`: report-read entries written by the current code, verified by the code of 767d657 and of ea9ecb2). |

`tools/evidence_run.py` writes the dated folder for the evidence run. It also writes
`performed-by.md` there, saying an AI agent performed the checks in that folder. It is the only
agent-built tool that resets the deployment, and it runs only in stage 2.

The Compose-stack output of `tools/m7_grants.sql` of 6 December 2026, before migration 0011,
is in `docs/phase6/part3_decisions.md`; it shows the five insert-only tables only. The expected
output since migration 0011 is `migration_0011/m7_after.txt`: the same five tables and
triggers, and SELECT, INSERT and UPDATE with no DELETE on the twelve mutable tables that the
file listed on 10 December 2026. Since the pull request "Phase 6: Documentation sync" the
third query also lists `record_key`, so it shows thirteen mutable tables, each with SELECT,
INSERT and UPDATE and no DELETE. The deployer re-runs the same SQL on the deployed database for M7.
