# Phase 6 Part 1 decisions: anchor and traceability

This file records Part 1's baseline, the differences Part 1 found between the Final Cycle
Implementation Spec of 30 November 2026 and main, and how each was settled, as General Rules 7
and 9 of that specification require. Part 1 covers REQ-06, REQ-14, AC-06, LIM-02 and LIM-04.
It was written on 1 December 2026, in milestone 0. Later milestones add to it.

Nothing here comes from memory or guesswork. Where a fact could not be checked, it says
unknown.

## 1. Baseline

- main is 767d6575cf3204c345cefeb43561a83f562f594c, short form 767d657, the merge of pull
  request 8 from phase5-integration, committed on 2026-11-21 at 22:21:37 UTC. Nothing has been
  pushed to main since. Checked with git ls-remote on 1 December 2026.
- CI run 80 on main, workflow CI, id 44956346413, event push, head 767d657, conclusion success,
  on 2026-11-21. Test job: ruff "All checks passed!", ruff format "236 files already
  formatted", mypy "Success: no issues found in 215 source files", unflagged suite "1767
  passed, 82 skipped", flagged suite "1849 passed", acceptance gate step passed. Image job: HTTP
  acceptance runner "185 passed" with 0 skipped, Model 5 runner "model5: all examples passed",
  Phase 4 and Phase 5 demo steps passed.
- phase6-integration was created from 767d657 and pushed on 1 December 2026, under decision 8
  in section 5. Its first CI run, run 82, id 46790417314, event push, head 767d657, succeeded.
  As expected before Rule 8, its flagged suite, acceptance gate, HTTP runner, Model 5 runner and
  both demos were skipped; static checks, the unflagged suite and the image build ran.
- phase6-part1-anchor was created from 767d657.
- The local counts on 767d657 are in section 10.

## 2. Chain-head history

The workflow is .github/workflows/chain-head.yml. Its cron line is 17 3 star star star, on line
22, that is 03:17 UTC every day.

| Run | Id | Event | Created, UTC | Result |
| --- | --- | --- | --- | --- |
| 1 | 45018362838 | schedule | 2026-11-22 11:39:05 | failure at a git step, before chain-heads existed |
| 2 | 45083092748 | workflow_dispatch | 2026-11-22 23:24:31 | success: the new-series run, reset_count 0, 3 entries, appended 2 lines |
| 3 | 45181274353 | schedule | 2026-11-23 13:10:25 | failure |
| 4 | 45408568343 | schedule | 2026-11-24 13:56:05 | failure |
| 5 | 45620926807 | schedule | 2026-11-25 13:10:42 | failure |
| 6 | 45823513716 | schedule | 2026-11-26 12:51:06 | failure |
| 7 | 46001130651 | schedule | 2026-11-27 12:44:10 | failure |
| 8 | 46142371258 | schedule | 2026-11-28 11:58:34 | failure |
| 9 | 46260880383 | schedule | 2026-11-29 12:10:28 | failure |
| 10 | 46433772823 | schedule | 2026-11-30 13:57:53 | failure |
| 11 | 46749580769 | schedule | 2026-12-01 21:30:20 | failure |

- The log of every one of runs 3 to 11 shows reset_count=190 and "anchor: MISMATCH seq=3".
  The logs of runs 3, 4, 10 and 11 also show the export valid with 14 entries. Run 11's log
  shows version=767d657.
- Scheduled runs start 8 to 18 hours after the 03:17 UTC cron time: runs 3 to 11 were created
  between 11:58 and 21:30 UTC. GitHub delays scheduled runs, and the actual start cannot be
  predicted.
- The specification stops at run 10. Run 11 is newer and has the same result.

## 3. The chain-heads branch and its ruleset

- chain-heads is 62c3991, one commit by the github-actions bot on top of 767d657, message "chain
  head 2026-11-22 (new series, run 45083092748)". It adds heads.jsonl only.
- heads.jsonl line 1 is the new-series line: new_series true, reset_count 0, previous_seq null,
  previous_hash null, actor Shadiamw. Line 2 is the head: taken_at 2026-11-22T23:24:37Z,
  app_version 767d657, seq 3, hash
  42e5b1399c83fe474c026f82cec8f7f875a57addd44b6af3828361c0a2f194b6, entries_checked 3. Line 2
  has no reset_count, as Rule 2 says.
- The repository ruleset chain-head, id 27863758, is active on refs/heads/chain-heads with the
  rules deletion and non_fast_forward and no bypass actor listed. It was created on 2026-11-22
  at 23:27:22 UTC.

## 4. How the current CI conditions handle pull requests into main

Checked on 767d657 for decision 9 in section 5.

- ci.yml runs on every push and every pull_request, lines 3 to 5.
- Each of the six step conditions, on lines 49, 52, 74, 100, 107 and 116, ends with the clause
  github.base_ref == 'main'. The four on lines 74, 100, 107 and 116 sit inside !cancelled() and
  a pair of round parentheses; the two on lines 49 and 52 are plain.
- github.base_ref is set only for pull_request events, to the branch the pull request targets.
  So a pull request into main runs the flagged suite, the gate, the HTTP runner, the Model 5
  runner and both demos through that clause, and a push to any branch other than main,
  phase4-integration or phase5-integration skips them.
- The comment on lines 44 to 47 says the same: "and on pull requests into main".
- CONDITION_95 in tests/test_stack_config.py, lines 23 to 26, holds the same condition text,
  and test_the_95_conditions_are_unchanged at line 58 counts 4 guarded and 2 plain uses.
- So today a pull request into phase6-integration runs none of those steps, and neither would
  it after spec Rule 8 as written, which adds only github.ref_name == 'phase6-integration'.
  Decision 9 closes this gap in milestone 1 by also adding github.base_ref ==
  'phase6-integration', the same way pull requests into main are handled.

## 5. Decisions made by the user on 1 December 2026

1. Part 1 may change tests/reports/test_submission.py. The only change is moving the PDF read
   above the ledger snapshot in test_submission_hash_mismatch_is_409.
2. Part 1 changes the last-entry assertion at line 197 of
   test_the_report_has_one_ledger_entry_and_the_chain_verifies in
   tests/reports/test_report_storage.py, recorded here under General Rule 9.
3. test_reading_a_stored_report_appends_nothing is renamed to
   test_reading_a_stored_report_appends_one_view_per_read. tools/check_acceptance.py does not
   name it. Part 4 must cite the new name in the INV-8 row at docs/models/phase5_models.md line
   206.
4. Part 1 updates items 8, 9 and 10 of docs/operations.md, including line 350 of item 9.
5. The first restart of the anchor series covers the 190 resets of 22 and 23 November 2026.
   When it happens it passes mechanically only. The 190 resets stay unexplained until the
   other team answers spec open question 2. This file and docs/operations.md must never present
   them as explained.
6. Part 1 may change tests/fixtures/phase5/README.md for the two report-step rows.
7. Part 4 fixes README.md line 989. Part 1 only records it here and tells Part 4.
8. Part 1 creates and pushes phase6-integration from 767d657. Done on 1 December 2026.
9. In milestone 1, the six CI conditions also cover pull requests whose base branch is
   phase6-integration, mirroring the github.base_ref == 'main' clause, so that the pull
   requests of Parts 2, 3 and 4 run the flagged suite, the gate and the HTTP runner. This is a
   deliberate deviation from spec Rule 8, which names only the branch. CONDITION_95 changes to
   match.
10. The workflow-text tests go in commit 5 with the chain-head.yml change, not in commit 4, so
    that every commit is green.
11. Rule 7, report-read logging, is built later as its own pull request 2. That pull request is
    built but not merged until the user says so. Contract row A8 is proposed and the other team
    has not answered. No cut-off date is set.

    Note of 7 December 2026: superseded on 7 December 2026. Rule 7 is merged only after the
    end of Wednesday 9 December 2026, Eastern time, and only if the other team has not
    objected by then; otherwise it is removed. Contract row A8 stays proposed by us and not
    agreed by the other team.

    Note of 7 December 2026: the built behaviour differs from the A8 text of 30 November 2026
    in one case. A report read returns 500 INTERNAL_ERROR and stores nothing when the
    EVENT_VIEWED entry cannot be recorded, and concurrent report reads wait on the ledger lock
    (app/ledger/service.py lines 4 to 6 and 60). This was disclosed to the other team in
    writing on 7 December 2026.

    Note of 9 December 2026: the team decided on 9 December 2026 to merge Rule 7 into
    phase6-integration, not into main, on the assumption that the other team does not object.
    The statement above that Rule 7 is merged only after the end of Wednesday 9 December 2026,
    Eastern time, now applies to the merge into main: Rule 7 reaches main only after the end of
    Wednesday 9 December 2026, Eastern time, and only if the other team has not objected by
    then. If they object, Rule 7 is removed from phase6-integration by reverting its commit on a
    new branch before any merge into main. Contract row A8 stays proposed by us and not agreed
    by the other team.
12. Still open: who made the 190 resets; who may dispatch chain-head.yml; who the deployer is,
    answered on 10 December 2026: Bhanu Adaveni;
    whether the instructor sign-off covers checks performed by an agent.

## 6. Differences found against the specification, and how each was settled

General Rule 9 says every name in the specification was checked against 767d657 on 30 November
2026. Part 1 found these differences.

1. Rule 7 breaks test_submission_hash_mismatch_is_409 in tests/reports/test_submission.py,
   which no part owns: line 174 takes the ledger snapshot, line 178 then reads the PDF report,
   and line 180 asserts the ledger is unchanged. Settled by decision 1.
2. Rule 7 breaks test_the_report_has_one_ledger_entry_and_the_chain_verifies, which the
   specification does not name: line 197 of tests/reports/test_report_storage.py asserts the
   event's last entry is REPORT_ASSEMBLED after two reads. Settled by decision 2.
3. After Rule 7 the name test_reading_a_stored_report_appends_nothing, at line 176 of
   tests/reports/test_report_storage.py, would be false, and docs/models/phase5_models.md line
   206 cites it. Settled by decision 3.
4. docs/operations.md holds stale text outside items 2, 5 and 9, which Rule 10 lists. Item 8,
   lines 307 and 308, says to follow item 5's restart after every reset. Item 9, line 350, says
   a legitimate reset fails the next anchor run until a person restarts the series, which Rules
   1 to 6 make false. Item 10, lines 372 and 374, says POD_VIEWER_KEY and POD_BASE_URL are not
   created. Settled by decision 4.
5. The first restart will itself have no booked window, yet Rule 10 treats such a restart as
   possible tampering. Settled by decision 5.
6. tests/fixtures/phase5/README.md, line 21 and lines 26 to 29, describes each report step as
   one REPORT_ASSEMBLED, which Rule 7 makes stale. No part owns it. Settled by decision 6.
7. README.md line 989 says every later report request writes nothing. README belongs to Part 4,
   and Part 4 Rule 1 does not list this line. Settled by decision 7.
8. The specification does not say who creates phase6-integration. Settled by decision 8.
9. Under spec Rule 8 as written, a pull request into phase6-integration would not run the
   flagged suite, the gate or the HTTP runner, because github.ref_name is then the merge ref.
   Settled by decision 9.
10. The specification's chain-head history stops at run 10; run 11 exists with the same result.
    Recorded in section 2. Nothing to settle.
11. The specification gives 03:17 UTC as the run time; the runs start 8 to 18 hours later.
    Recorded in section 2. Nothing to settle.
12. docs/evidence/bookings.md, to which Rule 10 points, does not exist on main; Part 3 creates
    it. The pointer is dangling until Part 3 merges. Nothing to settle.
13. tests/phase6 and docs/phase6 do not exist on main. Part 1 created docs/phase6 with this file.
    Every part that adds a test under tests/phase6 adds an empty tests/phase6/__init__.py; an
    identical empty file merges cleanly. Part 1's choice; no answer was needed.
14. Rule 1 does not say what happens when a /healthz reading is not HTTP 200 or has no integer
    reset_count. Part 1's choice: the run fails and appends nothing. No answer was needed.
15. The Actions variable POD_BASE_URL and secret POD_VIEWER_KEY cannot be listed from Part 1's
    environment. Run 11's log shows "GET /v1/ledger/export: HTTP 200", which needs both, so they
    exist; who created them is unknown.

## 7. Rule 7 reverses Phase 5 decision D19

Rule 7 makes each successful report read append one EVENT_VIEWED entry. This reverses Phase 5
decision D19, which is decision 252 at docs/decisions.md line 2010: "D19. Reading a stored
report appends nothing; assembly, submission and erasure append." The reason, from decision D3
in section 6 of the specification: REQ-14 says "views or changes an event record", and a report
shows the whole record. Under decision 11 the reversal is built as pull request 2 and is not
merged until the user says so.

## 8. What Part 4 must be told

- Row A8, exactly as spec Part 4 Rule 4 gives it: "GET /v1/events/{event_id}/report and GET
  /v1/reports/{report_id}: each successful read appends EVENT_VIEWED for the event and the
  caller", kind Change, built by Part 1, proposed and not yet agreed. Part 1 changes nothing in
  it.
- The new test name test_reading_a_stored_report_appends_one_view_per_read, for the INV-8 row
  at docs/models/phase5_models.md line 206, under decision 3.
- README.md line 989 is stale after Rule 7 and is Part 4's to fix, under decision 7.

## 9. Still open

- Who made the 190 resets between 22 November 2026 at 23:24 UTC and 23 November at 13:10 UTC:
  unknown, spec open question 2.
- Who may dispatch chain-head.yml by hand: unknown, spec open question 3.
- Who the deployer is: unknown, spec open question 8. Note of 10 December 2026, by the Part 4
  agent: the deployer is Bhanu Adaveni.
- Whether the instructor's sign-off covers checks performed by an agent: unknown, spec open
  question 9.
- The live deployment was not called in milestone 0. Its last known state then was from run 11
  on 2026-12-01 at 21:30 UTC: version 767d657, reset_count 190. Note of 10 December 2026, by
  the Part 4 agent: a later dated reading is run 18, id 48355990732, on 2026-12-09 at 16:59 UTC,
  which logged reset_count=200 and version=ea9ecb2 and failed at its anchor step with
  anchor: MISMATCH seq=3, the same failure as runs 3 to 17. Commit ea9ecb2 is not on main;
  phase6-integration carries the same two route commits as patch-equivalent copies with new
  hashes.

## 10. Local proof for milestone 0

Run on 1 December 2026 on phase6-part1-anchor at 767d657, before this file was committed, with
Python 3.12 in a virtual environment outside the repository, native PostgreSQL 16 on port 5432
after tests/sql/bootstrap_roles.sql, and Docker 29.9.3. The database URLs and keys were set in
the shell from ci.yml lines 23, 24 and 77 and were not written to any file.

| Step | Command | Local result | CI run 80 |
| --- | --- | --- | --- |
| Static checks | ruff check . | "All checks passed!" | same |
| Static checks | ruff format --check . | "236 files already formatted" on tracked files | "236 files already formatted" |
| Static checks | mypy | "Success: no issues found in 215 source files" | same |
| Unflagged suite | pytest --ignore=tests/acceptance | 1767 passed, 82 skipped | 1767 passed, 82 skipped |
| Flagged suite | pytest --run-integration --ignore=tests/acceptance | 1849 passed | 1849 passed |
| Acceptance gate | python tools/check_acceptance.py test-results-integration.xml | exit 0, all 18 criteria passed | passed |
| Stack health | curl http://127.0.0.1:8000/healthz | HTTP 200 | passed |
| HTTP runner | pytest tests/acceptance | 185 passed, 0 skipped in acceptance.xml | 185 passed, 0 skipped |
| Model 5 runner | python tools/run_model5.py | "model5: all examples passed" | same |
| Phase 4 demo | python tools/demo_phase4.py | "demo ok" | passed |
| Phase 5 demo | python tools/demo_phase5.py | "demo ok" | passed |

Two differences in how the local run was made, neither in the code under test:

- ruff format counted 237 files while the untracked plan file
  docs/plans/part1_implementation_plan.md was in the working copy; ruff 0.17.1 also checks
  Markdown. With that file excluded the count is 236, as in CI.
- docker compose up -d --build --wait could not build the image here: pip inside the build
  could not verify this environment's proxy certificate. The image was built instead from a
  copy of the Dockerfile kept outside the repository that adds only two lines after the FROM
  line, copying the proxy's CA bundle in and setting PIP_CERT to it, and tagged with the four
  compose image names. The stack was then started with docker compose up -d --no-build --wait.
  The Dockerfile in the repository was not changed. docker-compose.yml passes no GIT_SHA
  build argument, so the local /healthz showed version null.

## 11. Milestone 1, 1 December 2026: Rule 8, CI for phase6-integration

- Rule 8 is built. In .github/workflows/ci.yml each of the six step conditions now also holds
  github.ref_name == 'phase6-integration', directly after the phase5-integration term, and
  github.base_ref == 'phase6-integration', directly after the github.base_ref == 'main'
  clause. The comment that names the integration branches now also names phase6-integration
  and pull requests into it. It needed one more line, so the conditions moved down by one: they
  are now on lines 50, 53, 75, 101, 108 and 117, and the comment runs from line 44 to line 48.
  CONDITION_95 in tests/test_stack_config.py matches the new text.
- Decision 9 is a deliberate deviation from spec Rule 8. Rule 8 names only the branch, that is
  github.ref_name == 'phase6-integration'. On a pull_request event github.ref_name is the merge
  ref, so that term alone would run the flagged suite, the acceptance gate, the HTTP runner, the
  Model 5 runner and both demos only after a merge into phase6-integration, never on the pull
  requests of Parts 1 to 4. The added github.base_ref == 'phase6-integration' clause handles
  pull requests into phase6-integration the same way github.base_ref == 'main' already handles
  pull requests into main, so every part's pull request is proved in CI before it merges.
- The milestone 0 image was built locally from a copy of the Dockerfile kept outside the
  repository, with the proxy certificate added for pip, as section 10 says. The local stack
  results are supporting evidence only. CI remains the authority for the image, because CI
  builds it from the Dockerfile in the repository.
- ruff 0.17.1 checks Markdown files as well as Python files. So the file count that ruff format
  prints in CI includes documents: CI run 80 printed 236, and CI run 83, id 46792955043, on
  phase6-part1-anchor after this file was added, printed 237. Every Markdown file added later
  must pass ruff format --check.

## 12. Milestone 3, 2 December 2026: Rules 1 to 6, the reset-aware chain head

- tools/chain_head.py decides each chain-head run, and .github/workflows/chain-head.yml runs it
  in one step in place of the old verify and append steps. tools/verify_ledger.py is unchanged;
  the tool runs it as a subprocess with the same Python, from its own folder.
- Rule 1, Part 1's choice for a bad /healthz reading: the download step fails on any HTTP code
  other than 200 for the first /healthz, the export and the second /healthz. The tool then
  fails, and appends nothing, when either reading is missing, cannot be read, is not JSON, is
  not a JSON object, or has no integer reset_count. A string, a float or a boolean is not an
  integer, and a negative number is refused as well. Two readings that differ fail with "reset
  during download, run again".
- Key order of the restart line: series_restart, old_reset_count, new_reset_count, taken_at,
  run_id, previous_seq, previous_hash. It has no seq and no hash key, so the unchanged
  tools/verify_ledger.py --anchor skips it and reads the head line after it. taken_at is the
  taken_at of the run that writes it, and run_id is the workflow's run id.
- Key order of the head line: taken_at, base_url, app_version, seq, hash, recorded_at, verify,
  reset_count. The first seven keys are the ones the workflow wrote before, in the same order;
  reset_count is added last. The new-series line keeps its order: new_series, reason,
  reset_count, previous_seq, previous_hash, actor.
- The head entry is chosen as before: the export's entry with the highest seq. app_version is
  the version field of /healthz, now the second reading, which is taken at the same point as
  the single reading before. verify holds valid, entries_checked and first_mismatch from the
  first line of tools/verify_ledger.py's output, as before.
- New-series mode keeps today's previous_seq and previous_hash: those of the last head line if
  the heads file has one, otherwise null.
- Dates are compared as parsed times, never as strings: taken_at has whole seconds and
  recorded_at has milliseconds, both ending in Z. As strings, 10:00:00.500Z sorts before
  10:00:00Z; a test checks that the tool treats it as half a second later.
- The entry-1 guard compares the export's entry 1 recorded_at with the taken_at of the last head
  line in the heads file. Entry 1 must be strictly later.
- The first scheduled run after the merge into main, if the deployment is as run 11 saw it,
  will restart the series for the 190 resets of 22 and 23 November 2026: line 2 of the real
  heads file inherits reset_count 0 from line 1, and both readings are expected to be 190. That
  restart will pass mechanically, but the 190 resets stay unexplained until the other team
  answers spec open question 2. This file never presents them as explained.
- The workflow can only be run after the merge into main, because the scheduled run and a
  manual run both check out main for the tools. Before then it must not be dispatched.
- Two small changes beyond the steps named in the instructions: the step "Log reset_count and
  version" now reads healthz_after.json, because healthz.json is no longer downloaded; and the
  cleanup step keeps healthz.json and verify.txt in its list, which is harmless, and adds the
  two new files.

## 13. Milestone 4, 2 December 2026: Rule 10, the operations note

Decided by the user on 2 December 2026: in new-series mode, previous_seq and previous_hash come
from the last head line if the heads file has one, and are null otherwise. This is the choice
Part 1 made in milestone 3 (section 12), and it stands.

Only docs/operations.md changed. Each passage, with its line numbers before and after, why it
changed, and the source of each fact:

- Item 2, the scripts/deploy-fly.sh bullet, lines 52 to 54, now 52 to 55. The sentence that the
  script passes no build argument is removed, because Rule 9 added the argument. The bullet now
  names the deploy line, scripts/deploy-fly.sh line 66, and says the check on lines 8 to 13 is
  not in d9205f2, the commit the item was first read from.
- Item 2, new paragraph "Version at the last check", lines 70 to 74. The version 767d657 and
  reset_count 190 come from the log of chain-head run 11, id 46749580769, created on 1 December
  2026 at 21:30 UTC (section 2). Nothing later was checked, so the live state today is written
  as unknown, and so is the deployer (section 9). No deployer is named.
- Item 2, "Deploying with a version", lines 69 to 80, now 76 to 90. The manual fly deploy block
  with a placeholder commit is replaced by the redeploy procedure with scripts/deploy-fly.sh.
  Sources: scripts/deploy-fly.sh lines 8 to 12 (the stop on any output of git status
  --porcelain, untracked files included), line 13 (GIT_SHA from git rev-parse HEAD, seven
  characters), line 20 (the first Fly call) and line 66 (the build argument); Dockerfile lines 6
  and 7; decision 295 for /healthz and the dashboard. The clean-checkout statement follows from
  lines 8 to 12: the deploy must be made from a clean checkout of the merged main commit. The
  script repeats attach, the bootstrap SQL and fly secrets set on every run; what setting the
  secrets again does to running machines was not checked and is written as unknown.
- Item 2, new paragraph "After the documents-only merge", lines 92 to 97. Source: Phase 6
  specification, decision D5 and Part 3 Rule 15, which allow a second merge into main that
  changes no file the image copies; Dockerfile lines 11 to 17 for what the image copies. So
  /healthz keeps showing the earlier commit while main is one commit ahead, and that is expected.
- Item 5, "Anchoring", lines 200 to 208, now 217 to 255. The old text described the workflow
  before Rules 1 to 6. The new text describes Rules 1 to 6 as built in tools/chain_head.py
  (its docstring and _run) and .github/workflows/chain-head.yml, and gives the three kinds of
  heads.jsonl line with their keys in order, as in section 12. The fact that line 2 of
  heads.jsonl at 62c3991 has no reset_count is from section 3.
- Item 5, the audit S-6 paragraph, lines 217 to 222, now 264 to 271. The sentence marking the
  branch protection and dispatch rights as unverified is replaced by the ruleset facts: chain-head,
  id 27863758, created on 22 November 2026 at 23:27 UTC, active on refs/heads/chain-heads, rules
  deletion and non_fast_forward, no bypass actor (section 3). Who may dispatch the workflow is
  unknown (section 9).
- Item 5, lines 224 to 226, now 273 to 277. "None exists yet" is replaced: the variable, the
  secret and the branch exist. Sources: run 11's log shows the export downloaded with HTTP 200,
  and chain-heads is at 62c3991 from run 2, id 45083092748 (sections 2 and 3).
- Item 5, new paragraph "A restart must be explained by a booked reset", lines 279 to 286. Sources:
  app/api/test_routes.py lines 1 to 4, 69 and 73 for POST /v1/test/reset and its REVIEWER or
  VIEWER keys; app/harness.py line 713 for the console's suite runner; migrations/versions/
  0010_ledger_ops.py lines 116 to 118, which give the application role SELECT only on
  platform_counter; Phase 6 specification Part 1 Rule 10 for the comparison with the bookings.
- Item 5, new paragraph "The first restart", lines 288 to 293. Sources: section 3 for the last
  head, section 9 for the time window of the 190 resets, and decision 5 of section 5: the restart
  passes mechanically only and the resets stay unexplained.
- Item 5, new paragraph "Scheduled runs start late", lines 295 to 298. Source: section 2, runs 3
  to 11 created between 11:58 and 21:30 UTC.
- Item 5, new checklist for the first scheduled run after the merge and the redeploy, lines 300
  to 308. It states no outcome; none of those runs has happened.
- Item 5, the restart runbook, lines 240 to 253, now 322 to 336. A reset no longer needs a
  manual restart, so the runbook is kept only for a first series with no head line. The failure
  text "no head line in heads file (a new series is started by hand)" is from tools/chain_head.py
  _last_head. The new-series previous_seq and previous_hash follow the user's decision above.
- Item 8, the Reset bullet, lines 307 and 308, now 390 and 391. It no longer asks for a manual
  restart after every reset; it points to the automatic restart and the booking comparison.
- Item 9, line 350, now lines 433 and 434. The limit is now that a raised reset_count restarts
  the series and is trusted only if compared with the bookings. The report-read bullet of Rule 10
  is not added; it belongs to milestone 5.
- Item 10, lines 372 and 374, now 456 and 458. "Not created" is replaced for POD_VIEWER_KEY and
  POD_BASE_URL: both exist, because run 11 downloaded the export.

The bookings file is a dangling pointer for now. docs/operations.md points to
docs/evidence/bookings.md, which does not exist on main or on this branch; Part 3 creates it
(section 6, item 12). Until then no restart line can be compared with a booking.

Left unchanged although now stale, because the milestone allows no other change: item 4, lines
182 to 184 of docs/operations.md, still says the anchor keeps failing until the series is
restarted by hand under the item 5 restart runbook. After a REGRESSED run with no reset that is
still true, but the runbook it names now covers a first series only.

What Part 3 needs so far: item 5 of docs/operations.md for row REQ-06 ANCHOR, including the
booking comparison and the late scheduled runs, so that a stage 2 booked window allows for a
scheduled run that starts 8 to 18 hours after 03:17 UTC. Part 3 also creates
docs/evidence/bookings.md.

What Part 4 needs so far: the A8 row text, the renamed test
test_reading_a_stored_report_appends_one_view_per_read, and README.md line 989, as in section 8.

## 14. Milestone 4 correction, 2 December 2026: the redeploy command and item 4

The milestone 4 text of docs/operations.md item 2 told people to redeploy by running the whole
scripts/deploy-fly.sh. Section 5 of the Phase 6 specification does not allow that: after the
merge into main the deployer redeploys with fly deploy -a eu-ai-act-monitor-api --ha=false
--build-arg GIT_SHA= followed by the short main commit, and does not re-run the whole script,
which also re-runs role setup and sets secrets. The cause was the instruction given to the agent
for milestone 4, not the specification; the user said so on 2 December 2026.

- Item 2. The paragraph "Deploying with a version", lines 76 to 90 at 57ca650, now lines 76 to
  93, gives the direct command with GIT_SHA from git rev-parse HEAD cut to seven characters. The
  application name is the default of APP in scripts/deploy-fly.sh line 16. The paragraph says the
  command is run from a clean checkout of the merged main commit, that the person checks by hand
  that git status --porcelain prints nothing, untracked files included, because the direct
  command bypasses the script's check, and that /healthz must then report the same seven
  characters as version, against which every manual check is recorded. The deployer is not
  named; who deploys is unknown.

  Note of 11 December 2026: the deployer is Bhanu Adaveni.
- Item 2. A new paragraph, lines 95 to 102, says the whole script is for a first deploy only:
  it also attaches the database, re-runs the role setup and sets the three Fly secrets, and the
  effect of running it again on the live deployment is unknown. It keeps the facts that the
  script passes the build argument and refuses a dirty tree when it is run (scripts/deploy-fly.sh
  lines 8 to 13, 20 and 66), because a later first deploy needs them. The paragraphs on the
  version at the last check and on the documents-only merge are unchanged.
- Item 4. The sentence that sent people to the manual restart runbook, lines 198 to 201 at
  57ca650 (lines 182 to 184 at 5045165, moved by the item 2 text of milestone 4), now lines 210
  to 216, matches what is built: with an equal reset_count a failed anchor check means the export
  no longer matches the last head, which is possible tampering and must be investigated; no
  anchor run restarts the series by itself then (Rule 3); a raised reset_count restarts it
  automatically (Rule 4), so a reset needs no manual restart; the manual new-series run only
  starts a first series when heads.jsonl has no head line. Who investigates, and how long it
  takes, is not stated, because it is unknown.
- The item 4 correction is in pull request 10, not in milestone 5, so that it stays if milestone
  5 is dropped. Section 13's note that item 4 was left stale no longer holds.
- Every other mention of deploy-fly.sh or of redeploying in docs/operations.md was read and left
  unchanged, because none tells a person to redeploy by running the whole script.

## 15. Milestone 5, 2 December 2026: Rule 7, report reads are views

Decided by the user on 2 December 2026, under decision D3 of the Phase 6 specification:

- Rule 7 as written in the specification. A successful GET /v1/events/{event_id}/report, in
  either format, and a successful GET /v1/reports/{report_id} each append one EVENT_VIEWED
  entry for that event and the caller, through audit.record_view. The first read appends it in
  the same transaction as REPORT_ASSEMBLED, after it. A refused request appends nothing: 400,
  401, 403, 404, 409 or 410. GET /v1/events/{event_id}/reports lists versions only and appends
  nothing. No new entry type is created.
- This reverses Phase 5 decision D19, decision 252 at docs/decisions.md line 2010, which said
  that reading a stored report appends nothing. The reason: REQ-14 says the system logs every
  time someone views or changes an event record, and a report shows the whole record, with the
  event data, the four harm fields and the determination. docs/decisions.md is not edited.
- Contract row A8 is proposed, and the other team has not agreed to it. Nothing in the code,
  the tests or the documents calls it agreed. The pull request for this milestone was opened as
  a draft and held until the user said so.

  Note of 11 December 2026: row A8 is proposed by us, not agreed; no objection was received by
  the deadline; kept at the team's decision on 10 December 2026.

  Note of 10 December 2026, by the Part 4 agent: the hold has ended for `phase6-integration`.
  Rule 7 merged into it on 9 December 2026 as pull request 11. All four parts, the Rule 7
  change and the Pod interface routes (pull request 17, 10 December 2026) are now on
  `phase6-integration`. Row A8 is proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026. The merge into main waits for the team's
  decision.

What changed in the code: app/api/report_routes.py calls audit.record_view after
reports.assemble_or_get in get_report and commits once, for the first read and for every later
read; the assembly log line still follows the commit. get_report_by_id calls audit.record_view
with the stored report's event after the 404 check, then commits. Every refusal is raised
before record_view, so a refused request appends nothing. In app/reports.py only the module
docstring, the get_by_id docstring and the step 8 comment changed; they cited D19 and now point
to this rule. REPORT_ASSEMBLED stays the last write of assembly, so EVENT_VIEWED follows it.

Tests, and why each changed:

- New in tests/reports/test_report_api.py: test_each_successful_report_read_appends_one_event_viewed,
  test_the_first_read_appends_event_viewed_after_report_assembled (which also shows that when
  the view cannot be appended the assembly is rolled back with it),
  test_a_read_by_id_appends_one_event_viewed_for_its_event, test_a_refused_report_read_appends_nothing
  and test_the_report_listing_appends_nothing. The last two pass on the code before Rule 7 too,
  because nothing was appended then; they stay as guards.
- test_retrieval_by_id_roles_format_and_unknown_id: the by-id read now expects one new
  EVENT_VIEWED by rev-1 for the report's event, in place of no change.
- test_concurrent_first_requests_assemble_one_report: also asserts exactly 20 EVENT_VIEWED for
  the 20 reads, and still exactly one REPORT_ASSEMBLED.
- tests/reports/test_report_storage.py: test_reading_a_stored_report_appends_nothing is renamed
  test_reading_a_stored_report_appends_one_view_per_read and now expects six EVENT_VIEWED by
  rev-1 for six reads. In test_the_report_has_one_ledger_entry_and_the_chain_verifies the
  last-entry assertion now expects REPORT_ASSEMBLED, EVENT_VIEWED, EVENT_VIEWED at the end after
  the two reads, as the user decided.
- tests/reports/test_submission.py: in test_submission_hash_mismatch_is_409 the PDF read moves
  above the ledger snapshot, because that read is now a view. Nothing else in the file changed.
  The test passes on the code before Rule 7 as well, because there the read appended nothing.
- tests/acceptance/test_ac08_report_guard.py, outside the file list the user gave for this
  milestone, changes on line 70 only, which the user approved on 2 December 2026. In
  test_after_a_disposition_the_guard_passes_to_the_phase_5_report the first report read now
  adds two entries, REPORT_ASSEMBLED and then EVENT_VIEWED, so the line expects before + 2 in
  place of before + 1. The test runs only in the HTTP acceptance runner, so the dry run of the
  plan did not find it; in its old form it fails on the new stack with "assert 6 == (4 + 1)" for
  both tiers. Its name is unchanged. File, line, old count, new count: test_ac08_report_guard.py,
  line 70, before + 1, before + 2.
- The user also allowed, on 2 December 2026, any other test under tests/acceptance whose only
  needed change is an expected ledger entry count that Rule 7 makes false, keeping every
  assertion exact. A search of every report read in tests/acceptance found no other such count:
  test_ac07_harm_fields.py line 72 and test_ac08_report_guard.py lines 28 to 34 assert on a 409
  refusal, which still appends nothing; test_ac13_report.py lines 75 to 85 assert no count;
  test_ac14_role_matrix.py lines 146 and 161 assert on denied reads, which still append
  nothing; test_ac18_erasure.py takes its first export E0 after its report read at line 78, and
  its later reads at line 120 are refused with 410. test_phase5_contract.py reads unknown ids
  only. The HTTP acceptance runner passed, 185 tests and 0 skipped, with line 70 the only change.
- Model 5: in tests/fixtures/phase5/model5_examples.json, example 1 step 8 and example 2 step 8
  now expect the audit delta REPORT_ASSEMBLED and then EVENT_VIEWED by rev-1. Example 4 step 6,
  the 409 NO_DISPOSITION read, still expects nothing. tests/fixtures/phase5/README.md changes
  only in the two passages that describe those report steps. tools/run_model5.py and
  tools/check_acceptance.py are unchanged, and no name in check_acceptance.py changed.

What Part 4 must be told:

- docs/models/phase5_models.md line 206, the INV-8 row, still cites
  test_reading_a_stored_report_appends_nothing and says reading a stored report appends
  nothing. The test is now test_reading_a_stored_report_appends_one_view_per_read, and the row
  must cite that name.
- README.md line 989 still says every later report request writes nothing. It is stale under
  Rule 7 and is Part 4's to fix; Part 1 did not change it.

  Note of 11 December 2026: this is no longer so. README.md lines 1040 and 1043 now say that
  every successful report read appends EVENT_VIEWED for the reader.

Note of 10 December 2026, by the Part 4 agent: both were done in pull request 13, merged into
phase6-integration on 9 December 2026. The INV-8 row cites the new test name, and both README
report rows say every successful read appends EVENT_VIEWED for the reader.

What Part 3 should know: a report read now appends EVENT_VIEWED. An erasure-chain check, or
evidence that counts ledger entries across a report read, must expect one more entry per
successful read, and two on the first read.

How to drop this milestone cleanly: do not merge its pull request and close it, or, if it was
already merged into phase6-integration, revert its single commit there. Nothing else in Part 1
depends on it.
