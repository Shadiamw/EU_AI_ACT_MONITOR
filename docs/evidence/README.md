# Evidence folder (Phase 6 Part 3)

Dated evidence from Part 3 stage 2, from the M6 check performed by a named member of our
team, and from the deployer's checks goes here. Stage 1 (the tooling) writes no dated results. Stage 2 has not started: the
user has not approved the merge into main, the deployer has not redeployed, and no booked
window is recorded as open.

Folder names are `YYYY-MM-DD-<7-char version>`, matching `/healthz` `version`. Every file
that records a check performed by the Part 3 agent states that an AI agent performed it.
Keys never appear in this folder.

| Path | What it holds |
| --- | --- |
| `bookings.md` | Booked windows for any reset, clock advance or suite run (Part 3 Rule 8). |
| `article_check.md` | Part 4's article check. Part 3 reads it for the ARTICLES row. |
| `<date>-<version>/` | One stage 2 run: `/healthz`, demo output, acceptance output and JUnit, start and end times. |
| `<date>-<version>/m1/` … `m5/` | Screenshots, receiver logs, exports and helper output for that check. |

`tools/evidence_run.py` writes the dated folder for the evidence run. It also writes
`performed-by.md` there, saying an AI agent performed the checks in that folder. It is the only
agent-built tool that resets the deployment, and it runs only in stage 2.

The Compose-stack expected output of `tools/m7_grants.sql` is recorded in
`docs/phase6/part3_decisions.md`. The deployer re-runs the same SQL on the deployed
database for M7.
