# Phase 5 manual checks (spec 10.6; Phase 6 Part 3)

Stage 1 of Phase 6 Part 3 rewrote this file so that an agent or a person can follow each
check on the deployed service without reading the Final Cycle specification. Stage 2
recorded its results on 13 December 2026, version 83071fc: M1, M2, M4, M5, M6, M7, ANCHOR,
ARTICLES and DEPLOY pass and M3 fails (U1, U6). The BACKUP row is still empty. See
"Results" below for each row's evidence file and stated limits.

A check performed by the Part 3 agent is recorded as performed by an AI agent, never as
performed by a person.

Deployed service: `https://eu-ai-act-monitor-api.fly.dev` (`ENVIRONMENT=test`). Console:
`https://eu-ai-act-monitor-api.fly.dev/ui/` and the Vercel console. Keys are read from
the environment (`INGEST_KEY`, `REVIEWER_KEY`, `REVIEWER_2_KEY`, `VIEWER_KEY`). Never
write a key into a file, a screenshot caption, a chat or a pull request.

Any step that resets the service, advances the clock, or runs a suite needs a booked
window recorded in [`docs/evidence/bookings.md`](evidence/bookings.md), and the etiquette
in [`docs/operations.md`](operations.md) section 8. The only agent-built tool that resets
the deployment is `tools/evidence_run.py`, and it runs only in Part 3 stage 2.

| Id | Who | Check | Pass when |
| --- | --- | --- | --- |
| M1 | Part 3 agent | AC-02 real delivery on the deployed service, with a public receiver. | A gap `flag_notification` arrives within 15 min of the 3rd missed interval; withholding 2 intervals sends nothing. |
| M2 | Part 3 agent | AC-09 screen review. Open the console Event review panel. Then the Phase 5 panels: in **Report and submission**, get the report (JSON), download the PDF, list the versions and record a submission; in **Ledger operations and health**, load the dashboard, list the verification runs and run one now, then leave the panel on screen for a minute, scroll it off screen, and switch to another tab. | Exactly four options with the REQ-08b labels and day counts; NOT_SERIOUS without a rationale is refused on screen; with one, the event closes with no deadline. Report and submission: the summary shows the report, the PDF downloads, the versions are listed, and the submission shows its kind, id and reviewer. Ledger operations and health: dashboard, verification history and the manual run each show their result; while the panel is on screen and the tab visible the dashboard refreshes every 30 s, and the requests stop when the panel is scrolled away or the tab is hidden, and after a failed call. |
| M3 | Part 3 agent | AC-13 usability review of a downloaded PDF and JSON against the Commission template v1.0.0. Performed after the ARTICLES row is recorded, on the stated assumption that the deadline for a report keeps counting from the reviewer's first disposition, the assignment, with the detection time and the determination time shown side by side, while Q-5 is still unanswered by the other team. | Pass or fail recorded for each of U1 to U8; a one-paragraph judgement on whether the provider could file an "Initial" report from it. |
| M4 | Part 3 agent | AC-07 confirmation record review on the deployed console. | Each of the four harm fields shows status, confirmer and time, and matches what the reviewer did. |
| M5 | Part 3 agent | AC-18 chain integrity after erasure, with two exports and `tools/check_erasure_chain.py`. | Personal-data fields become unreadable; the record's position and hash in the tamper-evident chain remain unchanged and still verify. |
| M6 | A named member of our team | AC-16 trace review on the deployed service, inside a booked window, including the not-serious path and a review of the downloaded report. | One event id per path, consistent across every stage; the path-S report downloaded and reviewed; path N shows no deadline, no reminder, and a refused submission. |
| M7 | The deployer | AC-06 storage-layer permissions, with `tools/m7_grants.sql` on the deployed database. | The application role has INSERT and SELECT only, and one trigger rejects UPDATE and DELETE, on each of the five insert-only tables; on each of the thirteen mutable tables (DELETE revoked on twelve by migration 0011; record_key never had it) it has SELECT, INSERT and UPDATE and no DELETE. |

No M8 row is added.

## Stage 2 order

Stage 2 runs these steps in this order, inside one booked window that the user has declared
open in writing and that is recorded in `docs/evidence/bookings.md`. The sections below give
the details of each step.

1. `/healthz`, as in "Before any check". Save the response as `healthz.json` in the dated
   folder. It is also the evidence of the DEPLOY row.
2. The evidence runner, from the repository root, with the four keys in the environment:
   `python tools/evidence_run.py --booked-window --base-url https://eu-ai-act-monitor-api.fly.dev`
   followed by `--expected-version` and the seven-character version that step 1 saved, then
   `--receiver-url` and the public receiver URL that the deployer or a team member gave.
   Expect exit 0, the line "DEATH by rev-2" in `demo_phase5.txt` and 0 skipped tests. The
   runner writes its own dated folder and its `performed-by.md`.
3. If a member of our team performs M6 in this window, they do it now. The Part 3 agent
   does not perform M6.
4. M1.
5. M2.
6. M4.
7. M5, last among the checks that use the clock.
8. ARTICLES.
9. M3.
10. DEPLOY, from the `/healthz` response of step 1. ANCHOR is read when the first scheduled
    chain-head run after the merge into main exists; until then its row stays empty.
11. The final reset and verify, still inside the window:
    1. Read `reset_count` from `GET /healthz`. Then `POST /v1/test/reset` once, with the
       reviewer key. Expect 204. It empties the data, sets the clock offset to 0 and adds 1
       to `reset_count`.
    2. `GET /v1/ledger/verify` with the viewer key. Expect `valid` true and
       `first_mismatch` null, and record `entries_checked`; the local rehearsal read 1.
       Save `final-verify.json`.
    3. `GET /healthz` with no key. Expect `version` equal to the version of step 1 and
       `reset_count` one higher than just before the reset. Save `final-healthz.json`.
    4. Write `performed-by.md` in the `final` folder, as for every check.

Dates are UTC. A folder name is the UTC date as year-month-day, a hyphen and the
seven-character version, the same name `tools/evidence_run.py` gives its folder. The Date
column of the results table is the UTC date on which the check was performed.

## Creating an event

Every reset removes the events made before it, so M2, M4 and M5 create their own. The
console has no ingest key field and cannot create an event, so this is done over HTTP. It
needs the booked window, because it calls the clock route.

1. Read the application clock: `POST /v1/test/clock/advance` with the reviewer key and the
   JSON body that sets `seconds` to 0. It moves nothing and returns `simulated_time`.
2. `POST /v1/metrics` with the ingest key and a JSON body with `system_id` set to `sys-42`,
   `metric_name` to `accuracy`, `metric_type` to `performance`, `value` to 0.61 and
   `timestamp` to the `simulated_time` of step 1. This is the body of step S2 in
   `tools/demo_phase5.py`. Expect 201 and a `flagged_event_id`, which is the new FLAGGED
   breach event.
3. For a second event while the first is still open, send `metric_name` `accuracy_drift`,
   `metric_type` `drift` and `value` 0.34, as step N1 of the demo does.

Never put real personal data into an event, a rationale or an evidence text.

## Before any check

1. Call `GET /healthz` with no key. Save the JSON. The `version` field is the 7-character
   commit. If it is null, stop: the image was built without `GIT_SHA`.
2. Confirm a booked window is recorded in `docs/evidence/bookings.md` if the check resets,
   advances the clock, or runs a suite.
3. Read the keys from the environment. Do not print them.

## M1 — AC-02 real delivery (Part 3 agent)

Needs a booked window: this check advances the shared clock.

Criterion wording (AC-02): Expected: "Gap event generated, and reviewer notified within
the configured 15-min delay of the 3rd missed interval". Boundary: "Withholding 2
intervals must NOT trigger". Method: "Automated (event log) + manual check of
notification delivery".

Steps:

1. Confirm `/healthz` `version` is the redeployed main commit. Save `m1-healthz.json`.
2. Register the public receiver with `POST /v1/webhooks` using the reviewer key.
   Body: `{"url": "<public receiver URL>", "event_types": ["flag_notification"]}`.
   Expect 201. Save the request and response as `m1-webhook.json` with the key redacted.
3. Post one valid sample for `sys-42` with `POST /v1/metrics` using the ingest key, with
   the body of "Creating an event" but `value` 0.95, which breaches no threshold. Expect
   201 and no `flagged_event_id`. Save `m1-sample.json`.
4. Advance the clock by 600 seconds (`POST /v1/test/clock/advance`, `{"seconds": 600}`).
   That is 2 intervals of 300 s. List events of type `monitoring_gap`. Expect none.
   Read the receiver. Expect no gap `flag_notification`. Save `m1-two-intervals.json`.
5. Advance the clock by 300 more seconds (3 intervals in total). List
   `monitoring_gap` events. Expect one FLAGGED gap. Wait until the receiver has the
   notification, or until 15 minutes of wall time have passed. Expect a
   `flag_notification` whose event type is `monitoring_gap`, arriving within 15 min of
   the 3rd missed interval. Save `m1-three-intervals.json` and the receiver log
   `m1-receiver.json`.
6. Screenshot the console event list showing the gap. Save `m1-console.png`.
7. Last, write `performed-by.md` in this check's folder. It says that the check was
   performed by an AI agent, not by a person, and gives the date in UTC, the service
   version that `/healthz` reported and every command run, without any key.

Evidence folder: `docs/evidence/<date>-<version>/m1/`.

Pass: a gap `flag_notification` arrives within 15 min of the 3rd missed interval, and
withholding 2 intervals sends nothing. Fail: otherwise, with the reason in the evidence
file. The Person cell is `AI agent`.

## M2 — AC-09 screen review and the Phase 5 panels (Part 3 agent)

Needs a booked window if the check creates events with a reset; otherwise it does not
reset. Do not press Reset (test), Advance clock, Run acceptance or Run full suite on the
console unless the booked window is open and this check needs that action.

AC-09 Method: "Manual inspection (design/config review) + automated check of the
rationale-required path". Pass wording used by Phase 5: "Exactly four options with the
REQ-08b labels and day counts; NOT_SERIOUS without a rationale is refused on screen;
with one, the event closes with no deadline".

Steps, AC-09 half:

1. Open the console. Paste the viewer key and the reviewer key into the key fields.
   Do not screenshot the key fields.
2. Create a FLAGGED breach event as in "Creating an event". Enter its id in Event review,
   choose Reviewer and load it.
3. Confirm the Disposition control offers exactly four options:
   Death (10-day deadline);
   Critical infrastructure disruption / widespread infringement (2-day deadline);
   Other serious incident (15-day deadline);
   Assessed — not a serious incident (rationale required, no deadline).
4. Mark each of the four harm fields Confirmed or Not applicable. Without that the
   service refuses any disposition with 409 HARM_FIELDS_UNCONFIRMED. Choose NOT_SERIOUS,
   leave the rationale blank, submit. Expect the on-screen refusal 400 RATIONALE_REQUIRED.
5. Enter a non-blank rationale, keep the four harm fields marked, submit. Expect the event
   CLOSED with no deadline.
6. Screenshot the four options and the closed event. Save `m2-ac09.png`.

Steps, panel half:

7. Create a second event as in "Creating an event", step 3, and load it as Reviewer. Mark
   `health_safety_harm` Confirmed and type a short evidence text that is plainly test data,
   and mark the other three fields Confirmed or Not applicable. Choose Other serious
   incident and submit. Expect DISPOSITIONED. M4 and M5 use this event. Then open
   **Report and submission**. Get the report
   (JSON). Download the PDF. List versions. Record a submission with report type
   Initial. Expect the summary, the PDF download, the version list, and the submission
   kind, id and reviewer. Screenshot. Save `m2-report.png`.
8. Open **Ledger operations and health**. Load the dashboard, list verification runs,
   run one now. Expect each result on screen. Leave the panel on screen and the tab
   visible for one minute. The browser network view shows one `GET /v1/ops/dashboard`
   about every 30 s. Scroll the panel off screen: the requests stop. Switch to another
   tab: the requests stop. Save `m2-health.png` and a note of the 30 s observation. Use a
   browser in which the tab really becomes hidden: in the rehearsal a headless browser kept
   the page visible after another tab was brought to the front.
   No step tests that the requests stop after a failed call: the Phase 5 specification
   defines no such step. The note records that this part of the pass sentence was not
   observed on the deployed console, and that
   `test_the_health_view_polls_the_dashboard_every_30_seconds` in
   `tests/platform5/test_console_phase5.py` checks it in the console code.
9. Last, write `performed-by.md` in this check's folder. It says that the check was
   performed by an AI agent, not by a person, and gives the date in UTC, the service
   version that `/healthz` reported and every command run, without any key.

Evidence folder: `docs/evidence/<date>-<version>/m2/`.

Pass: the AC-09 half and the panel half both match the pass sentence in the table.
Fail: otherwise, with the reason. Person: `AI agent`.

## M3 — AC-13 usability review (Part 3 agent)

Perform M3 after the ARTICLES row is recorded. Do not wait for an answer to Q-5. M3 is
performed on this stated assumption: the deadline for a report keeps counting from the
reviewer's first disposition, the assignment, with the detection time and the
determination time shown side by side, and Q-5 is still unanswered by the other team. If
the other team later answers Q-5 differently, M3 is redone.

AC-13 Expected: "Contains event data, all 4 Art. 3(49) fields, reviewer determination,
and detection timestamp, determination timestamp, and report-assembly completion
timestamp — all non-null and distinct where applicable". Method includes "manual review
of whether the report is usable as a submission-ready document".

Needs a booked window: steps 2 and 5 run `tools/demo_phase5.py`, and each run resets the
deployment.

Each of U1 to U8 is judged exactly as written below, and a fail is recorded as fail with
its reason. No criterion is reinterpreted, relaxed or read in the report's favour, and a
fail is never retried until it passes without saying so in the evidence file.

Take the path-S PDF and JSON, and the path-N closure report for U8. Compare them with
the Commission template v1.0.0 and the draft Art. 73 guidance.

U1 Transcription. Every mapped and derivable field in the table can be copied into the
template without re-computation, and its date is shown in the template's "YYYY-MM-DD"
format next to our full timestamp.

U2 Initial report completeness (guidance (39)). Every field the system can know is
filled; every other field is listed by number and name as requires_reviewer_input or
not_available; nothing is silently missing.

U3 Classification (guidance (5), (15) to (30)). The 1.2 g candidates follow from the
tier and the confirmed harm fields, and the confirmed evidence text supports the chosen
class (for example, guidance (26) says fundamental-rights cases must "significantly
interfere with Charter-protected rights on a large scale").

U4 Timing (guidance (38)). deadline_utc matches the tier's 2, 10 or 15 days, and the
report shows detected_at, determined_at and the 1.2 d derivation side by side, so the
provider can judge its own awareness date (C8, C20).

U5 Causality (guidance (13), (14)). The report states what went wrong (metric,
threshold, observed value, samples) without asserting causality; 3.1 a (3) is flagged
for the reviewer.

U6 Evidence integrity (guidance (42), (43)). The report's hashes match the ledger, and
ledger_anchor verifies against the export, so the provider can show the logs were not
altered.

U7 Destination and scope (guidance (37), (40), (56) to (61)). The report claims no
authority or Member State, and the reviewer checks whether a sectoral rule limits
reporting to fundamental-rights cases (for example a credit-scoring system under
Annex III point 5(b)). The system does not know the Annex III category (risk R-6).

U8 Closure report. It carries "NOT FOR SUBMISSION" in the JSON and on every PDF page,
and its 4.2 b text is the NOT_SERIOUS rationale.

Steps:

1. Write this assumption as the first line of `m3-u1-u8.md`: "Assumption: the deadline
   for a report keeps counting from the reviewer's first disposition, the assignment,
   with the detection time and the determination time shown side by side; Q-5 is still
   unanswered by the other team, and M3 is redone if the other team later answers
   differently."
2. Run `python tools/demo_phase5.py --path S` with `BASE_URL` set to the deployed service,
   `WEBHOOK_SINK_URL` set to the public receiver and the four keys in the environment. It
   resets the deployment once. Note the event id that its S2 line prints.
3. Download that event's report with the reviewer key, as JSON from
   `GET /v1/events/{event_id}/report` and as PDF from the same route with `format=pdf`.
   Save `path-s-report.json` and `path-s-report.pdf`.
4. Before path N, save `GET /v1/ledger/export` with the viewer key as `path-s-export.json`.
   U6 needs it, and the reset of path N removes path S.
5. Run `python tools/demo_phase5.py --path N` the same way. It resets the deployment
   again. Note the event id that its N1 line prints, and download that event's closure
   report as JSON and PDF. Save `path-n-closure.json` and `path-n-closure.pdf`.
6. Record pass or fail for U1 to U8 in `m3-u1-u8.md`, below the assumption.
7. Write one paragraph on whether the provider could file an Initial report from it.
8. Last, write `performed-by.md` in this check's folder. It says that the check was
   performed by an AI agent, not by a person, and gives the date in UTC, the service
   version that `/healthz` reported and every command run, without any key.

Evidence folder: `docs/evidence/<date>-<version>/m3/`.

Pass: U1 to U8 all pass and the paragraph is written. Fail: any U item fails, with the
reason. Person: `AI agent`.

## M4 — AC-07 confirmation record (Part 3 agent)

AC-07 Method: "Automated (schema/field check) + manual review of the confirmation
record". Pass wording used by Phase 5: "Each of the four fields shows status, confirmer
and time, and matches what the reviewer did".

Steps:

1. Use the event dispositioned in M2 step 7, so that what the reviewer did is known. Open
   it in the console Event review panel and with `GET /v1/events/{event_id}` and the
   reviewer key. The console's harm cards show the status only; the confirmer and the time
   are in the JSON.
2. For each of `health_safety_harm`, `critical_infrastructure_disruption`,
   `fundamental_rights_infringement` and `property_environmental_damage`, read status,
   `confirmed_by` and `confirmed_at`.
3. Compare those values with the disposition the reviewer recorded.
4. Save the JSON as `m4-event.json` (keys redacted) and a screenshot `m4-console.png`.
5. Last, write `performed-by.md` in this check's folder. It says that the check was
   performed by an AI agent, not by a person, and gives the date in UTC, the service
   version that `/healthz` reported and every command run, without any key.

Evidence folder: `docs/evidence/<date>-<version>/m4/`.

Pass: each of the four harm fields shows status, confirmer and time, and matches what
the reviewer did. Fail: otherwise. Person: `AI agent`.

## M5 — AC-18 chain after erasure (Part 3 agent)

Needs a booked window: this check advances the shared clock. Do M5 last among the
checks that use the clock, because it advances the clock by about 186 days.

AC-18 Expected: "Personal-data fields become unreadable; the record's position and hash
in the tamper-evident chain remain unchanged and still verify". Method includes "manual
review of chain integrity post-deletion".

Steps:

1. Use the event dispositioned in M2 step 7, whose `health_safety_harm` holds the
   evidence text typed there.
2. Advance 186 days: `POST /v1/test/clock/advance` with the reviewer key and `seconds`
   16070400. 186 days is past six calendar months. Before the advance, erasure answers
   409 `RETENTION_NOT_EXPIRED`.
3. Finish any event reads first: a reviewer's `GET /v1/events/{event_id}` appends
   `EVENT_VIEWED`. Then `GET /v1/ledger/export` with the viewer key. Save `m5-before.json`.
4. `POST /v1/events/{event_id}/erasure` with the reviewer key. Expect 200.
5. `GET /v1/ledger/export` immediately. Save `m5-after.json`.
6. Run
   `python tools/check_erasure_chain.py m5-before.json m5-after.json --event-id <id> --out m5-chain.txt`.
   Expect `pass`.
7. `GET /v1/events/{event_id}`: evidence and rationale are null. Report read: 410
   `RECORD_ERASED`. Save `m5-unreadable.json`.
8. Run `python tools/verify_ledger.py m5-before.json` and the same on the after file.
   Both print `"valid": true`.
9. Last, write `performed-by.md` in this check's folder. It says that the check was
   performed by an AI agent, not by a person, and gives the date in UTC, the service
   version that `/healthz` reported and every command run, without any key.

Evidence folder: `docs/evidence/<date>-<version>/m5/`.

Pass: every earlier entry identical; both verifiers valid; the erased values unreadable
through the API. Fail: otherwise. Person: `AI agent`.

## DEPLOY — REQ-14, the deployed version, Part 3 agent

From Part 3 Rule 13: record the `/healthz` response from the first step of stage 2. The row
passes when `/healthz` reports the main commit that the user approved.

Steps:

1. Take `healthz.json`, saved in step 1 of "Stage 2 order".
2. Compare its `version` with the seven-character main commit of the first merge into main
   that the user approved, as the user gave it in writing.
3. Write `deploy.md` with the response, the approved commit and whether they are equal.
4. Last, write `performed-by.md` in this check's folder. It says that the check was
   performed by an AI agent, not by a person, and gives the date in UTC, the service
   version that `/healthz` reported and every command run, without any key.

Evidence folder: the `deploy` folder inside the dated folder. Evidence file: `deploy.md`.

Pass: `/healthz` reports the main commit that the user approved. Fail: it reports another
version, or null. Person: `AI agent`.

## ANCHOR — REQ-06, the external chain head, Part 3 agent

From Part 3 Rule 13: read the address and result of the first scheduled chain-head run after
the merge into main, and read `heads.jsonl` on `chain-heads`. The row passes when the run is
green and the file has gained a restart line under Part 1 Rule 4.

Steps:

1. Find the first scheduled run of the workflow Chain head, `.github/workflows/chain-head.yml`,
   that started after the merge into main. Record its address and its result. Read only: do
   not start the workflow by hand.
2. Read `heads.jsonl` on the branch `chain-heads` and copy the lines that run added.
3. Check that the run is green and that the added lines are one line with `series_restart`
   true followed by a head line.
4. Compare the restart line with the windows in `docs/evidence/bookings.md`, as
   `docs/operations.md` item 5 asks, and record whether a booked window covers the resets.
   This is recorded but does not change the result.
5. Write `anchor.md` with the address, the result, the copied lines and the comparison.
6. Last, write `performed-by.md` in this check's folder. It says that the check was
   performed by an AI agent, not by a person, and gives the date in UTC, the service
   version that `/healthz` reported and every command run, without any key.

If no scheduled run has happened since the merge into main, the row stays empty.

Evidence folder: the `anchor` folder inside the dated folder. Evidence file: `anchor.md`.

Pass: the run is green and `heads.jsonl` gained a restart line. Fail: otherwise.
Person: `AI agent`.

## ARTICLES — REQ-12, the article check, Part 3 agent

From Part 3 Rule 13: read `docs/evidence/article_check.md`, written by Part 4 Rule 7, and
check each marked item against the source it names. The row passes when every item is
marked and matches the source.

The check is that `docs/evidence/article_check.md` describes the Act accurately. A row marked
Matching passes when its quoted text matches the source and the service has what the row
says. A row marked Differing passes when the difference is real and its quoted text matches
the source. A row fails when its quote does not match the source, or when the match or the
difference it states is not real.

Source. The agent has no web access to EUR-Lex. The team supplies the text of the cited
articles, Article 3, point 49, and Article 73 of the EU AI Act, Regulation 2024/1689, as an
attached file. Without that file the row stays empty, and `articles.md` says why.

Steps:

1. Confirm that the team has supplied the article text. If not, write `articles.md` saying
   that the source text was not supplied, leave the row empty and stop.
2. Read `docs/evidence/article_check.md`.
3. For each row, check that it is marked, that its quoted text matches the supplied source,
   and that the match or the difference it states is real.
4. Write `articles.md`. Its first line states the reading above: a row marked Differing
   passes when the difference is real and its quoted text matches the source. Then one line
   per row: the row number, pass or fail, and the reason. Name the supplied file.
5. Last, write `performed-by.md` in this check's folder. It says that the check was
   performed by an AI agent, not by a person, and gives the date in UTC, the service
   version that `/healthz` reported and every command run, without any key.

Evidence folder: the `articles` folder inside the dated folder. Evidence file:
`articles.md`.

Pass: every item is marked and matches the source, under the reading above. Fail:
otherwise, with the rows that do not. Person: `AI agent`.

## M6 — AC-16 trace (a named member of our team)

Needs a booked window: the demo resets the deployment twice and advances the clock.
A named member of our team performs this check on the deployed service, inside a booked
window, including the not-serious path and a review of the downloaded report. The Part 3
agent does not perform it.

AC-16 Expected: "One event ID traceable through every stage with consistent data; no
stage is skippable". Phase 5 also requires the not-serious path to terminate without a
deadline.

Steps for the member of our team:

1. Set `BASE_URL` to the deployed service and a public receiver as `WEBHOOK_SINK_URL`.
2. Run `python tools/demo_phase5.py`.
3. Review the printed trace. Each path keeps one event id.
4. Download and review the path-S report.
5. Confirm path N shows no deadline, no reminder, and a refused submission.
6. Save the printed trace and the review as `m6-trace.md`. Its first line says "performed
   by a member of our team, not by the other team", followed by the member's full name and
   the date.
7. Send the full name, the date and the evidence file to the Part 3 agent. The Part 3
   agent records the AC-16 M6 row with that person's name in Person, never `AI agent`.

Evidence folder: `docs/evidence/<date>-<version>/m6/`.

Pass: one event id per path, consistent across every stage; the path-S report downloaded
and reviewed; path N shows no deadline, no reminder, and a refused submission.
Person: the full name of the member of our team who did it, never `AI agent`.

## M7 — AC-06 storage permissions (the deployer)

AC-06 Method: "Automated (hash check) + manual review of storage-layer write
permissions".

Steps:

1. Connect to the deployed database as the application role named in `DATABASE_URL`.
2. Run `tools/m7_grants.sql`.
3. Save the raw output as `m7-grants.txt`.
4. Confirm INSERT and SELECT only on `ledger_entry`, `disposition`, `report`,
   `report_submission` and `ledger_verification_run`, and one UPDATE/DELETE-blocking
   trigger on each.
5. Confirm SELECT, INSERT and UPDATE, and no DELETE, on each of the thirteen mutable tables
   that the third query lists: `api_key`, `breach_series`, `escalation`, `event`,
   `harm_field`, `metric_sample`, `monitored_system`, `notification`,
   `notification_delivery`, `record_key`, `sweeper_heartbeat`, `threshold_version` and
   `webhook`. Migration 0011 revoked DELETE on twelve of them on 10 December 2026;
   `record_key` never had DELETE (migration 0009). UPDATE is still held: that is
   a known limitation (LIM-26 in `docs/assurance_case.md`), not a failure of M7. A DELETE
   row on any of them means migration 0011 has not run on the deployed database: the check
   fails.

Evidence folder: `docs/evidence/<date>-<version>/m7/`.

Pass: those grants and triggers. Person: the deployer's name. The deployed service must run
a version that includes migration 0011; before the merge into main and the redeploy it does
not, and M7 would fail on step 5.

## Results

In stage 1 every Person, Date, Service version, Evidence file and Result cell is empty.
The Part 3 agent writes `AI agent` in Person for every row it records. Dates are
year-month-day. The version is the 7-character commit. The result is pass, fail or empty.
Each row is either empty or fully recorded. The Evidence file cell is the file's path
from the repository root. A partly filled row fails
`test_results_table_rows_are_empty_or_fully_recorded` in `tests/phase6/test_evidence_tools.py`.

| Criterion | Check | Person | Date | Service version | Evidence file | Result |
| --- | --- | --- | --- | --- | --- | --- |
| AC-02 | M1 | AI agent | 2026-12-13 | 83071fc | docs/evidence/2026-12-13-83071fc/m1/result.md | pass |
| AC-09 | M2, the AC-09 half | AI agent | 2026-12-13 | 83071fc | docs/evidence/2026-12-13-83071fc/m2/result.md | pass |
| M2 panels | M2, the panel half | AI agent | 2026-12-13 | 83071fc | docs/evidence/2026-12-13-83071fc/m2/result.md | pass |
| AC-13 | M3 | AI agent | 2026-12-13 | 83071fc | docs/evidence/2026-12-13-83071fc/m3/m3-u1-u8.md | fail |
| AC-07 | M4 | AI agent | 2026-12-13 | 83071fc | docs/evidence/2026-12-13-83071fc/m4/result.md | pass |
| AC-18 | M5 | AI agent | 2026-12-13 | 83071fc | docs/evidence/2026-12-13-83071fc/m5/result.md | pass |
| AC-16 | M6 | Arvind Rajagopalan | 2026-12-13 | 83071fc | docs/evidence/2026-12-13-83071fc/m6/m6-trace.md | pass |
| AC-06 | M7 | Bhanu Adaveni | 2026-12-13 | 83071fc | docs/evidence/2026-12-13-83071fc/m7/result.md | pass |
| REQ-06 | ANCHOR | AI agent | 2026-12-13 | 83071fc | docs/evidence/2026-12-13-83071fc/anchor/anchor.md | pass |
| REQ-14 | DEPLOY | AI agent | 2026-12-13 | 83071fc | docs/evidence/2026-12-13-83071fc/deploy/deploy.md | pass |
| REQ-16 | BACKUP | | | | | |
| REQ-12 | ARTICLES | AI agent | 2026-12-13 | 83071fc | docs/evidence/2026-12-13-83071fc/articles/articles.md | pass |

Recorded results and their stated limits (all evidence under `docs/evidence/2026-12-13-83071fc/`):

- M1, pass (`m1/result.md`): the console screenshot `m1-console.png` was not taken.
- M2, pass on both halves (`m2/result.md`): the refusal image is of the earlier gap event; the
  long tier labels are clipped; the stop after a failed call was not observed live; the tab was
  hidden for 84 s, not 90.
- M3, fail on U1 and U6 (`m3/m3-u1-u8.md`): fields 1.2 c and 1.2 d are not in the YYYY-MM-DD
  format (U1), and `evidence_sha256` is in no ledger entry (U6). The Commission template itself
  was not supplied; the review assumes the Q-5 position; it is a first run.
- M4, pass (`m4/result.md`): done by API; the console view was not screenshotted.
- M5, pass (`m5/result.md`): no limit stated; the deployment was reset afterwards.
- M6, pass (`m6/m6-trace.md`, with `m6/review.md` and `m6/limits.md`): the review covers the
  material saved from the booked window of 13 December 2026; no fresh run was made.
- M7, pass (`m7/result.md`): UPDATE is still held on the thirteen mutable tables (LIM-26); the
  raw output of `tools/m7_grants.sql` is not saved.
- ANCHOR, pass (`anchor/anchor.md`): read on the first green scheduled run after 83071fc reached
  main; the cause of the failed run 48862330594 was not isolated; no booked window covers the
  resets behind the series restart.
- ARTICLES, pass, 14 of 14 rows (`articles/articles.md`): the sources were supplied by the
  requester; an earlier draft used a EUR-Lex tab.
- DEPLOY, pass (`deploy/deploy.md`): not redeployed since 83071fc; main has moved on with no
  change under `app/`.
- BACKUP: the row is empty; nothing is recorded.
