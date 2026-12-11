# Phase 6 Part 3 decisions: deployed evidence and check tooling

This file records Part 3's choices and the differences Part 3 found between the Final Cycle
Implementation Spec of 30 November 2026 and main at 767d657, as General Rules 7 and 9 require.
Part 3 covers REQ-02, 06, 07, 08b, 12, 14 and 16, and AC-02, 06, 07, 09, 13, 16 and 18.

Nothing here comes from memory or guesswork. Where a fact could not be checked, it says
unknown. Stage 2 has not started.

## Baseline

- Branch `phase6-part3-evidence` is cut from main at 767d657.
- `origin/phase6-integration` already holds Part 1 (pull requests 9 and 10). Part 3 still
  starts from main, as section 5 of the specification says, and opens its pull request into
  `phase6-integration`.

## Differences from main at 767d657 (General Rule 9)

- `tests/phase6/` does not exist on main. Part 1 added `tests/phase6/__init__.py` on
  `phase6-integration`. Part 3 adds the same empty file so its tests can run before that
  merge. An identical add is the expected merge result.
- `docs/evidence/` does not exist on main. Part 3 creates it.
- Audit finding B6 is named in Part 3 Rule 9. The finding text is not in the repository.
  The one-line assertion added to
  `test_the_health_view_polls_the_dashboard_every_30_seconds` is
  `assert "pollDashboard();" in sync`: when the Health view becomes visible it loads the
  dashboard at once, then every 30 s. That is the behaviour M2's 30 s check observes.
- The U1 to U8 text is taken from the Phase 5 Implementation Specification section 3.3.4,
  lines 742 to 751 of the extracted `Phase5_Implementation_Spec.docx` (Downloads). The
  shared-folder path named in the Final Cycle spec was not present on this machine.

## Choices

| # | Choice | Reason |
| --- | --- | --- |
| P3-1 | `tools/evidence_run.py` takes flags `--base-url`, `--expected-version` and `--receiver-url`, plus `--booked-window`. | Rule 1 names the three inputs and the flag. Flags keep the refusal messages unambiguous. |
| P3-2 | A missing key, a local receiver, a missing flag and a bad version all exit 2 and print `refused: …`. No key value is printed. | Tests can tell a refusal from a failed run. |
| P3-3 | The runner sets `WEBHOOK_SINK_READ_URL` to the same public receiver URL. | The demo and the HTTP runner both read the channel back; a public receiver has one URL. |
| P3-4 | Saved files are written, then every key value is replaced with `[redacted]`. The JUnit file is redacted the same way. | Rule 2. Tests put a probe key in the environment and search every saved file. |
| P3-5 | `check_erasure_chain.py` infers the event id from the new `RECORD_ERASED` entry when `--event-id` is omitted. Extra new entries do not fail the check if earlier entries are unchanged, exactly one `RECORD_ERASED` for that event was added, and both exports verify. | Worker entries can appear on a live service. The M5 steps take the two exports immediately before and after the erasure so that, in practice, the only new entry is `RECORD_ERASED`. |
| P3-6 | `m7_grants.sql` uses `CURRENT_USER`, so the deployer connects with the application role from `DATABASE_URL` and never pastes the URL into the file. | Rule 5; General Rule 4. |
| P3-7 | The M2 table row stays one line that starts with `| M2 |` and contains "Report and submission", "Ledger operations and health" and "30 s". The longer step lists sit under their own headings. | Pinned by `test_phase5_docs.py`. |
| P3-8 | The results table Person, Date, Service version, Evidence file and Result cells are empty in stage 1. | Part 3 Rule 7. |
| P3-9 | Stage 2 is not started. No reset, clock or suite call is made against the deployment. | Part 3 Rule 10. The inputs of Rule 10 are not all present. |
| P3-10 | `docs/traceability.md` is not written in stage 1. Part 3 rebuilds it in stage 2, in the same commit as each recorded result. | Part 3 files owned, stage 2 only. |
| P3-11 | `test_results_table_rows_are_empty_or_fully_recorded` replaces `test_results_table_cells_are_empty_in_stage_1`. A row passes when it is empty or fully recorded: Person is `AI agent` or a name, Date is year-month-day with hyphens, the version is seven lowercase hexadecimal characters, the Evidence file is a path from the repository root to a file that exists, and Result is pass or fail. It also checks the twelve row names. | The old test would fail as soon as stage 2 records a result, and Part 3 Rule 15 and D5 allow no test change then. The version is a commit, so it is hexadecimal. The old test did not check the row names; the new one does. |

## Decisions of 7 December 2026

### M3 no longer waits for Q-5 (decision 3)

On 7 December 2026 the team overturned decision D6 of the Final Cycle Implementation
Spec, which kept M3 waiting for the other team's answer to Q-5, and with it the sixth step
of Part 3 Rule 12. The reason: the other team has not replied since 22 November 2026.

M3 is now performed after the ARTICLES row is recorded, on this stated assumption: the
deadline for a report keeps counting from the reviewer's first disposition, the
assignment, with the detection time and the determination time shown side by side, and
Q-5 is still unanswered by the other team. The assumption is the first line of
`m3-u1-u8.md`, and M3 is redone if the other team later answers differently.
`docs/manual_checks_phase5.md` says this in the M3 row of the first table and at the start
of the M3 section, and M3 has a new first step that writes the assumption.

### M6 is performed by a named member of our team (decision 5)

On 7 December 2026 the team decided that M6, the AC-16 trace, is performed by a named
member of our team, not by the other team. This replaces "performed by the other team" in
Part 3 Rule 6 and the twelve-row table of Part 3 Rule 7, and the third step of Part 3
Rule 12, which left the deployment to the other team.

The member performs M6 on the deployed service, inside a booked window, including the
not-serious path and a review of the downloaded report. The evidence file `m6-trace.md`
says "performed by a member of our team, not by the other team". The member sends their
full name, the date and the evidence file to the Part 3 agent, which records the AC-16 M6
row with that person's name in Person, never `AI agent`. No column is added to the results
table.

The Phase 5 demonstration of completion in Project Requirements.docx says "The other team
runs the complete AC-16 trace on the deployed service". The AC-16 Method, "Manual/analysis
trace review — a coherence judgment across stages rather than a single automated
assertion", does not say who performs it. Our team runs the trace instead.

`docs/manual_checks_phase5.md` changes the M6 row of the first table, the M6 heading, the
sentence that left the deployment to the other team, and the step list, which gains the
evidence file and the hand-over steps. `tests/phase6/test_evidence_tools.py` pins the M6
heading to "a named member of our team". `docs/evidence/README.md` no longer says the other
team performs a check.

## M7 expected output (Compose / local Postgres, application role)

Recorded on 2026-12-06 by running `tools/m7_grants.sql` against Compose Postgres on
port 5433 as `monitor_app`. Privileges, INSERT and SELECT only:

| table | privileges |
| --- | --- |
| disposition | INSERT, SELECT |
| ledger_entry | INSERT, SELECT |
| ledger_verification_run | INSERT, SELECT |
| report | INSERT, SELECT |
| report_submission | INSERT, SELECT |

Triggers, one each, `BEFORE DELETE OR UPDATE`:
`disposition_block_update_delete`, `ledger_entry_block_update_delete`,
`ledger_verification_run_block_update_delete`, `report_block_update_delete`,
`report_submission_block_update_delete`.

A granted UPDATE shows up as an extra `UPDATE` row for that table. The test
`test_m7_grants_show_insert_select_and_one_blocking_trigger` checks both.

Note of 10 December 2026, by Part 4: migration 0011 revoked DELETE from the application role,
and `tools/m7_grants.sql` now has a third query for the twelve mutable tables. The expected
output since then is `docs/evidence/migration_0011/m7_after.txt`: the five tables and
triggers above, unchanged, and SELECT, INSERT and UPDATE with no DELETE on each mutable table.

## Decisions of 9 December 2026

These follow the Stage 2 dress rehearsal of 8 December 2026, which an AI agent performed on a
local Compose stack. They are made on branch `phase6-part3-fixes`, cut from
`origin/phase6-integration` at 5648ddb, before the first merge into main, after which tools may
not change.

### P3-12. The evidence runner writes performed-by.md and names both versions on a refusal

Part 3 Rule 14 asks every evidence file to state that an AI agent performed the check. The
rehearsal found that the runner's saved files did not. `tools/evidence_run.py` now writes
`performed-by.md` into its dated folder as soon as the folder exists, so a failed run carries
it too. It says that the checks in the folder were performed by an AI agent, not by a person,
and gives the date in UTC, the version `/healthz` reported and the command line. The command
line holds no key, because keys are read only from the environment, and the file is redacted
like every other saved file.

A refusal for a wrong version now names the version `/healthz` reported and the one expected.
It keeps the words "other than the one given", which an existing test pins.

Each step list of M1 to M5 ends with a step to write `performed-by.md` in that check's folder.
M6 and M7 do not, because a person performs them and their evidence says so.

Tests: `test_runner_refuses_a_wrong_version` checks both versions;
`test_the_runner_writes_performed_by_with_the_utc_date_version_and_command` and
`test_performed_by_is_written_even_when_the_run_fails` are new.

This changes a file the image copies, `tools/evidence_run.py`, and a test. It does not change the
service's behaviour. The runtime diff of Part 4 Rule 6 must list it.

### P3-13. Path S of the demo confirms health_safety_harm when it revises to DEATH

Check U3 of M3 reads: "The 1.2 g candidates follow from the tier and the confirmed harm fields,
and the confirmed evidence text supports the chosen class". The rehearsal found that path S of
`tools/demo_phase5.py` revises the event to DEATH while `health_safety_harm` stays
NOT_APPLICABLE, so the report's only confirmed evidence is about fundamental rights. The cause
is in the demo, as reported: `Trace.dispose` sends every harm field as NOT_APPLICABLE and
confirms only `fundamental_rights_infringement` for a serious tier, and step S6 used it for
DEATH. The service is not the cause: `classification_candidates` in `app/report_template.py`
returns Death for the tier DEATH whatever the harm fields say, and the reviewer chooses them.

`Trace.dispose` takes an optional set of extra fields to confirm, each with evidence text, the
same CONFIRMED status the demo already sends for the rights field. Step S6 confirms
`health_safety_harm` with a fixed text that says it is demo data about a simulated scenario
and that no real person is involved. Unlike the rights field, the health field has no
pre-filled evidence for `sys-42`, so a CONFIRMED status with null evidence would leave the field
without text, and U3 asks for evidence text. S6 and S7 now also check that the field is
CONFIRMED, by the reviser in S6 and with that text in the report in S7. Step S5's
OTHER_SERIOUS disposition is unchanged.

No printed line changes. "DEATH by rev-2" and every other step line read as before; the
checks added only print on a failure.

This is a change to a demo, not to the service: nothing under `app` or `migrations` changes,
and the service behaves as before. `tools/demo_phase5.py` is copied into the image, so the
runtime diff of Part 4 Rule 6 must list it as a tools change with no behaviour change of the
service. The in-process trace, `tests/platform5/test_ac16_in_process.py`, still passes.

### P3-14. The step lists carry the stage 2 order and what an agent needs without the specification

The rehearsal found that an agent with only this repository could not follow stage 2: the
order of Part 3 Rule 12, the evidence run and three rows existed only in the specification.
`docs/manual_checks_phase5.md` now has:

- a "Stage 2 order" list: `/healthz`, the runner's command line, M6 if our member performs it
  in the window, M1, M2, M4, M5 last among the clock checks, ARTICLES, M3, DEPLOY and ANCHOR,
  and a final reset and verify with the `/healthz` and `/v1/ledger/verify` readings named, as
  step 10 of section G of the Phase 6 Integration Plan recommends;
- a statement that folder names and the Date column use UTC, which `tools/evidence_run.py`
  already uses;
- a "Creating an event" section, `POST /v1/metrics` with the ingest key and the body of step S2
  of the demo, its timestamp read by a zero-second clock advance, because every reset removes
  the events and the console has no ingest key field;
- in M2, each of the four harm fields marked Confirmed or Not applicable before submitting,
  because the service otherwise answers 409 HARM_FIELDS_UNCONFIRMED, and a second event
  dispositioned Other serious incident with health evidence text, which M4 and M5 then use;
- in M3, how to get the path-S and path-N reports with `tools/demo_phase5.py --path S` and
  then `--path N`, that each run resets so a booked window is needed, and that the export for
  U6 is saved before path N;
- in M5, an advance of 186 days in place of `retain_until`, which the event detail does not
  return;
- sections for the DEPLOY, ANCHOR and ARTICLES rows, taken from Part 3 Rule 13, with their
  evidence files `deploy.md`, `anchor.md` and `articles.md` and their pass wording.

"After a failed call" in M2. The Phase 5 specification, section 7.1, says only that the Health
view calls the dashboard every 30 seconds. No text there defines a way to make a call fail on
the deployed console, so no step defines it. The M2 steps now say that the check records this
part as not observed on the deployed console and point to
`test_the_health_view_polls_the_dashboard_every_30_seconds`, which checks the code path. The
pass sentence in the M2 row is unchanged.

The results table header, its twelve rows and the text of U1 to U8 are unchanged.

### P3-15. How the ARTICLES row is judged, and where its source comes from

Part 3 Rule 13 says the ARTICLES row passes "when every item is marked and matches the source".
Four rows of `docs/evidence/article_check.md`, 5, 9, 10 and 12, are marked Differing, so the
rule could be read two ways. On 9 December 2026 the user gave the reading: the check is that
`article_check.md` describes the Act accurately, and a row marked Differing passes when the
difference is real and its quoted text matches the source. The ARTICLES section states this,
and the agent writes it as the first line of `articles.md`.

The agent has no web access to EUR-Lex: in the rehearsal this environment's proxy refused it.
The team supplies the text of Article 3, point 49, and Article 73 as an attached file. Without
it the ARTICLES row stays empty, and so M3, which comes after ARTICLES, waits too.

### P3-16. U1 to U8 are judged as written

In the rehearsal U1 could be read two ways: the report states that its dates are the first ten
characters of each timestamp, but shows no year-month-day date next to fields 1.2 c and 1.2 d.
M3 now says that each of U1 to U8 is judged exactly as written and a fail is recorded as fail
with its reason, as Part 3 Rule 14 requires. The text of U1 to U8 is unchanged.

## Stage 2

Not done. Rows stay empty until Rule 10 holds.
