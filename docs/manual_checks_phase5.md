# Phase 5 manual checks (spec 10.6; Phase 6 Part 3)

Stage 1 of Phase 6 Part 3 rewrote this file so that an agent or a person can follow each
check on the deployed service without reading the Final Cycle specification. Stage 2 has
not started. Every Person, Date, Service version, Evidence file and Result cell below is
empty on purpose.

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
| M7 | The deployer | AC-06 storage-layer permissions, with `tools/m7_grants.sql` on the deployed database. | The application role has INSERT and SELECT only, and one trigger rejects UPDATE and DELETE, on each of the five insert-only tables. |

No M8 row is added.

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
3. Post one valid sample for `sys-42` with `POST /v1/metrics` using the ingest key.
   Expect 201. Save `m1-sample.json`.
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
2. Load or create a FLAGGED breach event. Open it in Event review.
3. Confirm the Disposition control offers exactly four options:
   Death (10-day deadline);
   Critical infrastructure disruption / widespread infringement (2-day deadline);
   Other serious incident (15-day deadline);
   Assessed — not a serious incident (rationale required, no deadline).
4. Choose NOT_SERIOUS, leave the rationale blank, submit. Expect an on-screen refusal.
5. Enter a non-blank rationale, submit. Expect the event CLOSED with no deadline.
6. Screenshot the four options and the closed event. Save `m2-ac09.png`.

Steps, panel half:

7. For a dispositioned serious event, open **Report and submission**. Get the report
   (JSON). Download the PDF. List versions. Record a submission with report type
   Initial. Expect the summary, the PDF download, the version list, and the submission
   kind, id and reviewer. Screenshot. Save `m2-report.png`.
8. Open **Ledger operations and health**. Load the dashboard, list verification runs,
   run one now. Expect each result on screen. Leave the panel on screen and the tab
   visible for one minute. The browser network view shows one `GET /v1/ops/dashboard`
   about every 30 s. Scroll the panel off screen: the requests stop. Switch to another
   tab: the requests stop. Save `m2-health.png` and a note of the 30 s observation.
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
2. Download the path-S JSON and PDF from the console or with the reviewer key.
3. Download the path-N closure JSON and PDF.
4. Record pass or fail for U1 to U8 in `m3-u1-u8.md`, below the assumption.
5. Write one paragraph on whether the provider could file an Initial report from it.
6. Last, write `performed-by.md` in this check's folder. It says that the check was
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

1. Open a dispositioned event in the console Event review panel, or
   `GET /v1/events/{event_id}` with the reviewer key.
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

1. Create or use an event that has been dispositioned, with personal data in a harm
   field or rationale. Note `retain_until` from the stored event (or advance until
   erasure is no longer 409 `RETENTION_NOT_EXPIRED`).
2. Advance the clock to `retain_until` (or 186 days, which is past six calendar months).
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

Evidence folder: `docs/evidence/<date>-<version>/m7/`.

Pass: those grants and triggers. Person: the deployer's name.

## Results

In stage 1 every Person, Date, Service version, Evidence file and Result cell is empty.
The Part 3 agent writes `AI agent` in Person for every row it records. Dates are
year-month-day. The version is the 7-character commit. The result is pass, fail or empty.
Each row is either empty or fully recorded. The Evidence file cell is the file's path
from the repository root. A partly filled row fails
`test_results_table_rows_are_empty_or_fully_recorded` in `tests/phase6/test_evidence_tools.py`.

| Criterion | Check | Person | Date | Service version | Evidence file | Result |
| --- | --- | --- | --- | --- | --- | --- |
| AC-02 | M1 | | | | | |
| AC-09 | M2, the AC-09 half | | | | | |
| M2 panels | M2, the panel half | | | | | |
| AC-13 | M3 | | | | | |
| AC-07 | M4 | | | | | |
| AC-18 | M5 | | | | | |
| AC-16 | M6 | | | | | |
| AC-06 | M7 | | | | | |
| REQ-06 | ANCHOR | | | | | |
| REQ-14 | DEPLOY | | | | | |
| REQ-16 | BACKUP | | | | | |
| REQ-12 | ARTICLES | | | | | |
