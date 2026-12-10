# Phase 6 Part 4 decisions: documents and evidence

Choices made while building Part 4, and the differences and missing inputs found, as General
Rules 7 and 9 require. Baseline: main at 767d657. Nothing here comes from memory: where a fact
could not be checked, this file says so.

## Baseline

- Branch `phase6-part4-documents` is cut from `origin/phase6-integration` at 76937d1 (Part 1,
  pull requests 9 and 10). Parts 2 and 3 are **not yet merged** into `phase6-integration`, so
  `origin/phase6-part2-metrics` (44602e9, pull request 12) and `origin/phase6-part3-evidence`
  (622ca10) are merged into this branch to let the matrix and the link tests see their files.
  The pull request into `phase6-integration` therefore also carries those two commits until
  they merge. When they do, merge `phase6-integration` into this branch, rebuild the matrix and
  re-run the runtime diff, as section 5 of the specification says.
- **Early merge, 8 December 2026.** Parts 2 and 3 merged into `phase6-integration` through pull
  requests 12 and 14, which then stood at 5648ddb. That commit was merged into this branch with a
  normal merge commit, 8643407. The merge was clean. `python tools/build_traceability.py --check`
  passed after it, so the matrix did not change. Pull request 11 is not in `phase6-integration`,
  and nothing that depends on it changed.
- **Final round, 9 December 2026.** Pull request 15, the Part 3 pre-main fixes through
  7e31596, and pull request 11, Part 1 Rule 7, merged into `phase6-integration`, which then stood
  at 09fb694. GitHub gives the merge of pull request 11 as 9 December 2026 at 18:03 UTC, which is
  1:03 PM Eastern time. That commit was merged into this branch with a normal merge commit,
  6b0f135. The merge was clean.
- Part 1 Rule 7, report-read logging, is merged into our integration branch,
  `phase6-integration`, on 9 December 2026. Row A8 is proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026. The deadline was the end of Wednesday 9 December 2026, Eastern time, and no reply from the other team had been received by 2:12 PM Eastern on 10 December 2026. Rule 7 is not live until
  the merge into main and the redeploy, which wait for the team's decision. Every document says
  so.

## Inputs, and what was not supplied (nothing was guessed)

| Input | What was done instead |
| --- | --- |
| `Project Requirements.docx` | Supplied on 7 December 2026 from the project shared folder; see P4-1 and P4-2 |
| `Contracts Schemas.docx` | Supplied on 7 December 2026 from the project shared folder; see P4-13 |
| The text of our 22 November reply, and the sender, time and subject of our request | Recorded as "not supplied" in `agreement.md` |
| The exact text of the 30 November request | Recorded as "not supplied" in `a8_request.md`. Its sender, time, recipients and subject were supplied on 7 December 2026 and are recorded there |
| The shared-folder path of the Phase 5 specification | The extracted `Phase5_Implementation_Spec.pdf` in Downloads was read for the criteria wording and LIM-01 to LIM-15 |
| The text of LIM-18, LIM-19, LIM-21, LIM-22 and LIM-25 | The assurance case lists them as "text not supplied" |
| The Phase 6 rubric | Not in the repository. The file set follows the five items of the course description |

## Decisions

| # | Choice | Reason |
| --- | --- | --- |
| P4-1 | The REQ-to-AC map in `tools/build_traceability.py` is the one in `Project Requirements.docx`, and no pair is marked UNVERIFIED | Read on 7 December 2026. Each criterion's heading there names its requirements. The five pairs marked UNVERIFIED before, AC-03 to REQ-03, AC-08 to REQ-08a, AC-10 to REQ-09, AC-11 to REQ-10 and AC-17 to REQ-15, match the document. Of the earlier map only AC-16 differed; no other pair differs |
| P4-2 | AC-16 maps to REQ-03, 04, 07, 08a, 08b, 09, 10 and 12, as at `Project Requirements.docx` line 157 | Part 4 Rule 5 says the map is that document's, and the user confirmed it on 7 December 2026. Those requirements stay partial until M6 passes. The forecast in the Final Cycle specification, section 8, lists REQ-03, 04, 08a, 09 and 10 as complete on automated evidence; the computed matrix is the record |
| P4-3 | Since 9 December 2026 the row "M2 panels" of the results table gates AC-09, and through it REQ-08b. AC-09 is complete only when its own row and the M2 panels row both pass; a fail in either, or an empty or missing panel row, keeps it partial, and its evidence cell names both files. Until 9 December 2026 the row gated nothing | The user's instruction of 9 December 2026. Part 3's step list in `docs/manual_checks_phase5.md` places the panel half inside M2, the manual check of AC-09: the section is headed "M2 — AC-09 screen review and the Phase 5 panels", and its pass line reads "Pass: the AC-09 half and the panel half both match the pass sentence in the table". Nothing in it places the panel half under another criterion or requirement. The Final Cycle Implementation Specification is not in the repository and could not be read again for this round; its Rule 5, as this file recorded before, names AC-09 M2 only, which does not place the panel half elsewhere. `tools/build_traceability.py` holds the link in `EXTRA_ROWS`, and tests in `tests/phase6/test_documents.py` cover a pass, an empty row, a missing row and a fail |
| P4-4 | A results row's evidence file must exist in the repository (a test), in addition to being non-empty | A named file that is not there is not evidence |
| P4-5 | Until 9 December 2026 the statement that report reads are logged was written as a plan, not a fact. Since then it is written as a fact of `phase6-integration`, with the status of row A8 | Part 1 Rule 7 merged into `phase6-integration` on 9 December 2026. The INV-8 row of `phase5_models.md` now holds: every successful report read appends EVENT_VIEWED for the reader. Row A8 is proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026, and Rule 7 is not live until the merge into main and the redeploy |
| P4-6 | The README opening describes the ledger milestones and Phases 3 to 6 | The specification says "all five phases". Documents of earlier planning phases are not in the repository, and the paragraph says so |
| P4-7 | Until 10 December 2026, README 17.4 said the deployment's `/healthz` reported `version` 767d657 when it was last read, on 6 December 2026. Since 10 December 2026 it gives the dated Chain head readings instead | The 6 December reading was a plain `GET /healthz`. It is superseded by run 18 of the Chain head workflow, id 48355990732, on 9 December 2026 at 16:59 UTC, which logged `reset_count=200` and `version=ea9ecb2` and failed at its anchor step with `anchor: MISMATCH seq=3`. See P4-22 |
| P4-8 | The assurance case and the reflection notes name the failed scheduled Chain head runs: run 1 on 22 November 2026 with a git error, and runs 3 to 18 from 23 November to 9 December 2026 with `anchor: MISMATCH seq=3`. Run 18 is the last run they read | Runs 1 to 16 were read on 7 December 2026 from the GitHub Actions history with read-only calls; the messages of runs 3 and 16 and the git error of run 1 were read in their logs. Runs 17 and 18 and run 18's reading, `reset_count=200` and `version=ea9ecb2`, come from the user's message of 10 December 2026, which also says run 18 failed at its anchor step with `anchor: MISMATCH seq=3` like runs 3 to 17 |
| P4-9 | `reflection_notes.md` states the commit authorship counts from git | It is a fact of the history. It makes no judgment |
| P4-10 | The article check compares names and time limits only, and marks rows 5, 9, 10 and 12 as differing | The Act's qualifiers, the start of the clock, the kind of days and the transmission to the authority are not in the report's field names or the service |
| P4-11 | The runtime diff is final, written again on 10 December 2026 | Written on 10 December 2026 on `phase6-final-alignment`, cut from `phase6-integration` at 583bc3b, the merge of pull request 17, with the commands written into the file's header: `git diff --name-status 767d657 HEAD` over the nine image paths, and `git log` over the service paths for the behaviour changes. The header names no commit outside this branch's history. It names three behaviour changes against main at 767d657: Part 1 Rule 7 in `app/api/report_routes.py` and `app/reports.py`, commit 566a910; `scripts/deploy-fly.sh`, commit e7aeb96 of Part 1 Rule 9; and the three Pod interface routes with the `/system/v1` prefix, in `app/api/discovery_routes.py` and `app/api/test_routes.py`, commit e0194bb, and `app/main.py`, commit 943c868. Nothing else changes service behaviour. `tools/evidence_run.py` and `tools/demo_phase5.py` are listed as changes with no change to service behaviour. The earlier versions of 7, 8 and 9 December 2026 named a branch commit, 09fb694 and then ccb102b, as the base; this one names 583bc3b |
| P4-12 | `docs/operations.md`, `docs/manual_checks_phase5.md`, `docs/decisions.md` and everything under `app/` are untouched | The specification forbids changing them |
| P4-13 | `docs/contract/pod_contract_phase5.md` merges `Contracts Schemas.docx` with the agreed rows | Part 4 Rule 4. The document's endpoint text matches `pod_spec.txt` word for word, so section 1.1 keeps that block; section 1.2 holds the data schema and the three examples, one paragraph per line. One difference is recorded there: the Event object gives `event_id` as a uuid, and the first open point agreed on 22 November 2026 makes ids opaque strings |
| P4-14 | REQ-14 carries one gap while `tests/reports/test_report_api.py` has no `test_each_successful_report_read_appends_one_event_viewed` | Without Part 1 Rule 7, report reads are not logged, yet AC-15 tests only detail views and edits, so REQ-14 would compute complete once DEPLOY passes. The tool checks the tree, so the gap disappears once pull request 11 merges. It did on 9 December 2026, when this branch took in the merge of pull request 11 |
| P4-15 | A test checks that every test cited in the INV-8 row of `phase5_models.md` exists in the tree | Pull request 11 renames the cited test; the test fails until the row is updated |
| P4-16 | `pod_contract_phase5.md` section 4 and the assurance case state the Q-4 and Q-5 positions as assumed by us, not agreed by the other team | The user's instruction of 7 December 2026. Both were asked on 30 November 2026 with no reply by 7 December 2026; they take effect after the end of Wednesday 9 December 2026, Eastern time, if the other team does not object. The 7 December notification said the shared contract would state the Q-5 position |
| P4-17 | A check whose Result is fail keeps the status partial; the text after it begins with "failed" and names the check and its evidence file, for example "partial. failed, M4 recorded fail in docs/evidence/m4/out.txt". Every REQ that names that criterion, or whose own row failed, shows the same text. A fail row never raises, whether Person is "AI agent" or a name | Decision of 7 December 2026: the four values of Rule 5 are kept so that a failure is visible in the text and no pinned name changes. Stage 2 may record a failed check, and tests cannot change after the first merge into main. The tool prints no totals, so there is no count to keep separate |
| P4-18 | No document says that the instructors were notified, told or informed of anything, or that the failed nightly runs were disclosed to them. The assurance case, the reflection notes and P4-8 no longer say so | Decision of 8 December 2026: nothing in the contract depends on the instructors, and the documents state only what the repository and the contract support. Kept: the facts of the failed Chain head runs; that the submitted Phase 5 report said the nightly chain-head run had not yet been seen; the two rulings that await the instructors, on checks performed by an AI agent and on the US region LIM-14; the sentence on instructor sign-off of the Change rows; and the quotes of our 22 November request and of the two messages of 7 December 2026, word for word |

## What this part does not do

- It sends nothing to the other team and records no reply: none was supplied.
- It marks no manual check as done. The results table is empty, so every manual half is partial.
- It does not claim the other team's agreement to A8. On 7 December 2026 the team decided that
  instructor sign-off of the Change rows is not sought, because the contract is an agreement
  between the two teams. The first line of `pod_contract_phase5.md` says so, and a test fails if
  that line changes. Two rulings still await the instructors: whether a check performed by an AI
  agent satisfies a criterion's wording on manual checks, and whether the US region (LIM-14) is
  acceptable.

## Differences from main at 767d657 (General Rule 9)

- README sections 2 to 4 are unchanged byte for byte (`tests/test_readme_example.py` parses
  them).
- README section 9 listed three worker values. The service returns eight keys, as the
  specification says, and section 16.2 lists the four Phase 5 fields.
- `docs/contract/pod_contract_phase5.md` did not exist; the Phase 5 test asserted that it did not
  exist, and that assertion is replaced.

## Final alignment, 10 December 2026

Decisions of the final alignment of the documents, on branch `phase6-final-alignment`.

| # | Choice | Reason |
| --- | --- | --- |
| P4-19 | The branch is cut from `phase6-integration` at 583bc3b, the merge of pull request 17, "Phase 6: Pod interface routes (Bhanu Adaveni)", which GitHub gives as merged on 10 December 2026 at 19:05 UTC, 2:05 PM Eastern. The gate was checked first: `docs/phase6/pod_interface_decisions.md` exists at that commit. An attempt on 9 December 2026 at 7:02 PM Eastern stopped at the gate, because that pull request was not yet merged | The user's instructions of 9 and 10 December 2026 |
| P4-20 | This agent edited files that Parts 1 and 3 and the Pod interface work own: `docs/operations.md` and `docs/phase6/part1_decisions.md` of Part 1, `docs/evidence/README.md` of Part 3, and `docs/phase6/pod_interface_decisions.md` of the Pod interface work. In the Part 1 decisions file each change is a dated note by the Part 4 agent, and the earlier text stays. `docs/manual_checks_phase5.md` of Part 3 is not changed | The user's instruction of 10 December 2026 names those files and statements. They held stale readings of the deployment and of the Rule 7 hold that the final documents must not carry. A dated note keeps each part's record of what it decided and when. Nothing under `app/` changed |
| P4-21 | The counts measured on 10 December 2026 at 583bc3b, run as CI runs them: ruff check, ruff format --check and mypy clean; `python tools/build_traceability.py --check` passes; unflagged suite 1958 passed and 82 skipped; flagged suite 2040 passed; `tools/check_acceptance.py` passes all 18 criteria; HTTP acceptance runner 195 passed and 0 skipped; Model 5 "model5: all examples passed"; the Phase 4 demo and the Phase 5 demo both "demo ok". They match the counts pull request 17 gave | Measured, not copied. The image job ran on a local stack whose image was built from the repository's Dockerfile with one local addition, the sandbox's certificate bundle for pip, because the sandbox's network intercepts TLS; base images came from `mirror.gcr.io` because Docker Hub refused pulls with HTTP 429. Nothing in the repository was changed for this |
| P4-22 | Deployment readings use only the facts the user gave on 9 and 10 December 2026: runs 3 to 17 of the Chain head workflow logged version 767d657; run 18, id 48355990732, on 9 December 2026 at 16:59 UTC, logged `reset_count=200` and `version=ea9ecb2` and failed at its anchor step with `anchor: MISMATCH seq=3`; ea9ecb2 is not on main, and `phase6-integration` carries the same two route commits as patch-equivalent copies; the deployer is Bhanu Adaveni. The command used to deploy is not stated. Run 19, created on 10 December 2026 at 18:33 UTC, exists and failed; its log was not read and nothing from it is used. The host that runs stage 2, the public receiver host and the person who does the real-browser half of M2 are not yet named, and `docs/evidence/README.md` says so | Every live reading is written as a dated reading with its source, never as a standing fact |
| P4-23 | Row A8 is written everywhere as: proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026. Its effects on a cross-team tester are listed in section 3 of the contract and in `a8_request.md`, from the code and the tests. The 5 second lock wait becoming a 500 is confirmed from `fly.toml`, `docker-compose.yml`, `app/ledger/service.py` and `app/errors.py`, not from a test | The user's instruction of 10 December 2026. The deadline, the end of Wednesday 9 December 2026, Eastern time, passed with no reply by 2:12 PM Eastern on 10 December 2026 |
| P4-24 | Where a document says what changed in the service since main, it names Rule 7, `scripts/deploy-fly.sh` and the three Pod interface routes with the `/system/v1` prefix, and says nothing else changes service behaviour. The runtime diff's header gives its commands and names only commits in the branch's history | The user's instruction of 10 December 2026; P4-11 |
| P4-25 | Named commits that are not ancestors of 583bc3b stay where they record where something came from or a dated reading: e4bdf4c, ea9ecb2, 264c97d and 08db2e9 in `pod_interface_decisions.md`; ea9ecb2 as the version run 18 logged, in README 17.4, `operations.md`, `docs/evidence/README.md`, the assurance case, the reflection notes, a Part 1 note and P4-7; 62c3991, the tip of `chain-heads`, in `operations.md` and `part1_decisions.md`; and 834555f, on `phase5-spec`, in `docs/decisions.md`. The README's route section now names the copies on `phase6-integration`, e0194bb and 943c868 | A commit that is not in the history is named only with what it is |
| P4-26 | Tests changed only where they pinned a text this alignment had to change, all in `tests/phase6/test_documents.py`: the A8 constants used by `test_every_a8_passage_states_the_9_december_status` and `test_no_document_still_says_rule_7_is_held`, `test_a8_request_md_records_the_request_what_followed_and_the_merge_rule`, `test_the_delta_status_line_says_agreed_and_has_row_a8`, `test_the_consolidated_contract_starts_with_the_status_line_and_lists_a8_separately`, `test_the_contract_status_table_matches_the_rest_of_the_contract` and `test_the_q4_and_q5_positions_are_stated_as_assumed_by_us_not_agreed`. No test was added | The user's instruction: no change to app code or tests except a test that pins a count or a text that must change |
| P4-27 | Counts and outputs dated to earlier runs stay as records of those runs: the test tables of README sections 10 to 12, the outputs of 6 December 2026 in `docs/install_and_demo.md`, the runs recorded in `part1_decisions.md`, and `docs/decisions.md` | Each names its own date or branch; none is stated as the current count. The current counts are P4-21 |

