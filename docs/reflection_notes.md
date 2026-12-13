# Reflection notes (a factual timeline, not the reflection)

A dated record of what each phase delivered and what was cut or changed, taken from the git
history and `docs/decisions.md`. **The team writes the reflection itself** in
`docs/reflection.md`; this file does not contain opinions, lessons or a judgment of how the work
went. Dates are the commit or merge dates in the repository (UTC where a time is shown).

## Timeline

| Date | What happened | Source |
| --- | --- | --- |
| 1 October 2026 | Initial commit | git history |
| 11 to 12 October 2026 | Ledger milestones M0 to M6: scaffold, canonical form and hashing, `ledger.append`, verify core and tamper detection, the standalone verifier | git history; decisions "M1" to "M6" |
| 15 October 2026 | Part 3 of Phase 3 (gap sweeper) merged, pull request 2 | git history |
| 17 to 18 October 2026 | Part 1 (detection and ingestion) implemented. Parts 1 to 3 integrated to the Phase 3 specification (pull request 3). The deployment branch merged (pull request 4). `pod_spec.txt` created | git history |
| 31 October to 1 November 2026 | Phase 4: the part branches merged into `phase4-integration` (Part 2 on 31 October, Parts 4 and 3 on 1 November), which merged into main as pull request 5 | git history; decisions 134 to 233 |
| 1 November 2026 | Phase 4 model diagrams added (pull request 6) | git history |
| 4 and 11 November 2026 | The staff autograder harness contract met, with the Fly deploy config; the cross-team harness aligned with the v2 testing interface | git history |
| 18 to 21 November 2026 | Phase 5: Part 1 (reports), Part 3 (ledger operations), Part 2 (records), Part 4 (platform) merged into `phase5-integration`, which merged into main as pull request 8 on 21 November | git history; decisions 234 to 353 |
| 22 November 2026 | The other team agreed contract rows Δ1 to Δ11 and A1 to A7 | [agreement.md](contract/phase5/agreement.md) |
| 22 November 2026 | Scheduled Chain head run 1 failed, with a git error, before the series of failures below began | GitHub Actions, workflow Chain head, run 1 |
| 23 November to 9 December 2026 | Scheduled Chain head runs 3 to 18 failed with `anchor: MISMATCH seq=3`, after the deployment's `reset_count` rose from 0 to 190; run 11 read 190 on 1 December 2026. Run 18, on 9 December 2026 at 16:59 UTC, logged `reset_count=200` and `version=ea9ecb2`, and failed at its anchor step like runs 3 to 17. Run 18 is the last run these notes read. The submitted Phase 5 report had said the nightly chain-head run had not yet been seen | GitHub Actions, workflow Chain head, runs 3 to 18, run 18 id 48355990732; the team, 7 December 2026, for the Phase 5 report |
| 30 November 2026 | The Final Cycle Implementation Specification written. The A8 request sent to the other team | [a8_request.md](contract/phase5/a8_request.md) |
| 1 and 2 December 2026 | Phase 6 Part 1 merged into `phase6-integration` (pull requests 9 and 10): the reset-aware chain-head check, the deploy script and CI changes | git history |
| 6 December 2026 | Phase 6 Part 2 opened as pull request 12. Part 3 stage 1 pushed to `phase6-part3-evidence` | git history |
| 7 December 2026 | The notification and the correction about row A8, Q-4, Q-5, the AC-16 trace and the resets sent to the other team | [agreement.md](contract/phase5/agreement.md) |
| 9 December 2026 | Pull request 15, the Part 3 pre-main fixes, and pull request 11, Part 1 Rule 7, merged into `phase6-integration`. No reply about row A8 had been received from the other team as of that date | GitHub pull requests 11 and 15 |
| 9 December 2026 | Pull request 16, a dated Part 1 note on Rule 7, and pull request 13, the Part 4 documents, merged into `phase6-integration` | GitHub pull requests 13 and 16 |
| 10 December 2026 | No reply about row A8 from the other team by 2:12 PM Eastern. The team decided to keep row A8: it is proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026 | The team, 10 December 2026 |
| 10 December 2026 | Pull request 17, the Pod interface routes by Bhanu Adaveni, merged into `phase6-integration`: `GET /v1/meta`, `GET /v1/me`, `GET /v1/test/clock` and the `/system/v1` prefix | GitHub pull request 17; [pod_interface_decisions.md](phase6/pod_interface_decisions.md) |

Commit authorship in git, counted on 6 December 2026: 162 commits under the name `Claude`, 18
`arajabucks23`, 13 `bhanuada1154`, 8 `Shadiamw` and 1 `atharej`. The repository does not say who
directed each commit. The manual checks that an AI agent performs are recorded as such in
[manual_checks_phase5.md](manual_checks_phase5.md).

## What each phase delivered

- **Ledger milestones.** The hash-chained, append-only ledger, its canonical form, `append`, the
  verifier and the standalone verifier with a fixture (README sections 1 to 4).
- **Phase 3.** Ingestion with threshold detection, the gap sweeper, notifications by webhook,
  `/healthz`, test reset and clock advance, CI and the Docker image (README sections 5 to 9).
- **Phase 4.** Review and harm fields (Part 1), dispositions and deadlines (Part 2), escalations
  and reminders (Part 3), and the console, the HTTP acceptance runner and the demo (Part 4)
  (README sections 10 to 13).
- **Phase 5.** Reports and submission, retention and erasure with per-event keys, ledger
  operations (nightly verification, dashboard, external chain head), and the platform and tester
  interface (README sections 14 to 17).
- **Phase 6.** Part 1: the reset-aware chain-head check, the deploy script that passes the
  version, and CI for the integration branch. Part 2: the metric emitter and a server-side AC-01
  test. Part 3 stage 1: the evidence tooling and the manual-check lists. Part 4: the documents
  in this folder. Part 1 Rule 7, the logging of report reads, was merged into our integration
  branch, `phase6-integration`, on 9 December 2026. Row A8, which it builds, is proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026. The Pod interface routes followed on 10 December 2026
  ([pod_interface_decisions.md](phase6/pod_interface_decisions.md)).

## What was cut or changed, and why

| Item | What happened | Why (as recorded) |
| --- | --- | --- |
| Evidently adapter | Not built. Declined under decision D2 of the Final Cycle specification | The service receives pushed samples; the emitter is our collection client. [metric_collection.md](metric_collection.md) says Evidently is not integrated |
| LIM-03 advisory slot | Not built (decision 319) | The specification defines no mechanism, and a real one needs a new test endpoint, which is a contract change. The control is the booking rule in `docs/operations.md` |
| LIM-07 dashboard item | Not built; the pinned shape governs (decision 340) | Audit finding F-02 |
| Purge of retained data | Not built (decision 242, D9) | AC-05 accepts presence at six months and one day |
| Automatic transmission to an authority, e-mail, named compliance officers, EU hosting | Out of scope | Phase 5 specification, section 1.3 |
| Report reads | Phase 5 decision D19 said reading a stored report appends nothing. Decision D3 of the Final Cycle specification reverses it | REQ-14 says "views or changes an event record", and a report shows the whole record. Built as Part 1 Rule 7, commit 566a910, and merged into our integration branch, `phase6-integration`, on 9 December 2026 through pull request 11, and into main on 11 December 2026 (pull request 22); it is live on a deployment from its first redeploy of main after that merge. A deployment built before that merge, such as the one logged by Chain head run 18, appends nothing on a report read. Row A8 is proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026 |
| AC-05 | Tested with a mocked clock | The requirement itself calls this a stated testing limitation |
| The Phase 6 rubric | Not in the repository | The file set of Part 4 follows the five items of the course description; the team compares it with the real rubric |
