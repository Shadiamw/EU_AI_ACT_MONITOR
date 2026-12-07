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
- Part 1 Rule 7 (report-read logging, pull request 11) is **not merged**. Row A8 is proposed by
  us, not agreed by the other team. Under the team's decision of 7 December 2026, Rule 7 is held
  until the end of 9 December 2026, Eastern time, then merged unless the other team objects; if
  they object, it is removed before the merge into main. Every document says so.

## Inputs that were not supplied (nothing was guessed)

| Input | What was done instead |
| --- | --- |
| `Project Requirements.docx` | The REQ-to-AC map in `tools/build_traceability.py` is built from the Phase 5 specification section 0.2, the Final Cycle specification section 8 and README 8.2. Five pairs are inferred and marked UNVERIFIED (P4-1) |
| `Contracts Schemas.docx` | `docs/contract/pod_contract_phase5.md` holds the agreed rows and the endpoint list of `pod_spec.txt`. It says plainly that the base document was not reproduced |
| The text of our 22 November reply, and the sender, time and subject of our request | Recorded as "not supplied" in `agreement.md` |
| The exact text and recipients of the 30 November request | Recorded as "not supplied" in `a8_request.md` |
| The shared-folder path of the Phase 5 specification | The extracted `Phase5_Implementation_Spec.pdf` in Downloads was read for the criteria wording and LIM-01 to LIM-15 |
| The text of LIM-18, LIM-19, LIM-21, LIM-22 and LIM-25 | The assurance case lists them as "text not supplied" |
| The Phase 6 rubric | Not in the repository. The file set follows the five items of the course description |

## Decisions

| # | Choice | Reason |
| --- | --- | --- |
| P4-1 | The pairs AC-03 to REQ-03, AC-08 to REQ-08a, AC-10 to REQ-09, AC-11 to REQ-10 and AC-17 to REQ-15 are marked "inferred, UNVERIFIED". The others name their source | The specifications pair the other criteria with a requirement and do not pair these five. They follow the test and route names. A person must compare them with Project Requirements.docx |
| P4-2 | AC-16 is mapped to REQ-12 only | The Final Cycle specification, section 8, lists `REQ-12 AC-16` and also lists REQ-03, 04, 08a, 09 and 10 as complete on automated evidence. The Phase 5 specification, section 0.2, lists more requirements for AC-16 as an end-to-end trace. If those also gate on AC-16, they become partial until M6 passes |
| P4-3 | The row "M2 panels" of the results table does not gate any status | The Rule 5 manual halves name AC-09 M2 only. The panel half is recorded and shown but is not a criterion |
| P4-4 | A results row's evidence file must exist in the repository (a test), in addition to being non-empty | A named file that is not there is not evidence |
| P4-5 | The statement that report reads are logged is written as a plan, not a fact | Part 1 Rule 7 is not merged. The INV-8 row of `phase5_models.md` says that on the merged code a stored report read appends nothing, and that the change is built and held |
| P4-6 | The README opening describes the ledger milestones and Phases 3 to 6 | The specification says "all five phases". Documents of earlier planning phases are not in the repository, and the paragraph says so |
| P4-7 | README 17.4 says the deployment's `/healthz` reported `version` 767d657 when it was last read, on 6 December 2026 | Checked by a plain `GET /healthz` on 6 December 2026. The same reading showed `reset_count` 196. The specification gives 190 for 23 November. The difference has not been investigated |
| P4-8 | The assurance case and the reflection notes name the failed scheduled Chain head runs: run 1 on 22 November 2026 with a git error, and runs 3 to 16 from 23 November to 7 December 2026 with `anchor: MISMATCH seq=3`. Run 16 is the last at the time of writing | Read on 7 December 2026 from the GitHub Actions history with read-only calls; the messages of runs 3 and 16 and the git error of run 1 were read in their logs. The failures were disclosed to the instructors in writing on 7 December 2026 |
| P4-9 | `reflection_notes.md` states the commit authorship counts from git | It is a fact of the history. It makes no judgment |
| P4-10 | The article check compares names and time limits only, and marks rows 5, 9, 10 and 12 as differing | The Act's qualifiers, the start of the clock, the kind of days and the transmission to the authority are not in the report's field names or the service |
| P4-11 | The runtime diff is provisional | It is run on this branch, which holds Parts 1 to 3 as merged here. It must be run again after the real merges and before the second merge into main (Part 3 Rule 15) |
| P4-12 | `docs/operations.md`, `docs/manual_checks_phase5.md`, `docs/decisions.md` and everything under `app/` are untouched | The specification forbids changing them |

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
