# Assurance case

What this service claims about regulatory compliance and about cybersecurity, the argument for
each claim, the evidence, and what the claim does not cover. Every link and every test named
here is checked by `tests/phase6/test_documents.py`: a link to a missing file or test fails CI.

**How to read it.** A claim is supported only by what is recorded. Where a check has not been
done, this file says "not done". Where a fact is unknown, it says "unknown". The status of every
requirement and criterion is computed in [traceability.md](traceability.md), not stated here.

**Who performed which checks.** The manual checks M1 to M5 and the ANCHOR, DEPLOY and ARTICLES
rows of the results table in [manual_checks_phase5.md](manual_checks_phase5.md) are performed by
an AI agent (the Part 3 agent), not by a person, and each is recorded there as performed by an AI
agent. The results table holds each check's result.
**Whether a check performed by an AI agent satisfies the wording of each criterion on manual
checks awaits the instructor's ruling.** M6 is performed by a named member of our team, not by
the other team. M7 and the backup record are for the deployer. Those checks are performed by
people.

**Limitations (LIM).** Each claim names the limitations that bear on it. The list is at the end.

## Part A. Regulatory compliance

The text of the Articles is Regulation (EU) 2024/1689 as published on EUR-Lex (read 6 December
2026, see [article_check.md](evidence/article_check.md)).

### A1. Article 72: post-market monitoring

**Claim.** The service receives a monitored system's metric samples, checks them against
thresholds, opens an event when a threshold is passed, and opens a monitoring-gap event when
samples stop for three intervals.

**Argument.** Samples are pushed to `POST /v1/metrics`. Each is stored with the time the server
received it, compared with the newest threshold version, and a breach appends a ledger entry.
The sweeper compares the last receive time with the system's interval.

**Evidence.**
[metric_collection.md](metric_collection.md);
`tests/part1/test_ingestion.py::test_ac01_cadence_twelve_samples_no_gap`;
`tests/part1/test_ingestion.py::test_drift_boundary`;
`tests/worker/test_gaps.py::test_ac02_two_missed_intervals_do_not_open_a_gap_and_three_do`.

**Does not claim.** The service does not fetch metrics; they are pushed. The emitter is our
collection client and the hour of AC-01 is simulated. Evidently is not integrated and no live
Evidently service was connected. The repository holds no post-market monitoring plan in the
sense of Article 72(3), and the service analyses data only against thresholds. Notifications go
to registered webhooks only (LIM-05, LIM-06). The first manual check of delivery (M1) is not done.

### A2. Article 73: reporting of serious incidents

**Claim.** The service lets a reviewer classify an incident, computes the deadline the Act
gives for that class, assembles a report with the Article 3(49) fields, and records a manual
submission.

**Argument.** The four tiers carry 2, 10 and 15 days, the limits of Article 73(3), (4) and (2).
The report names the four harm fields of Article 3(49)(a) to (d). Article 73(5), an incomplete
initial report followed by a complete one, is the submission kind INITIAL then FOLLOW_UP.

**Evidence.**
[article_check.md](evidence/article_check.md), which lists each item as matching or differing;
`tests/reports/test_report_schema.py::test_ac13_report_matches_the_schema`;
`tests/part2/test_disposition_api.py::test_ac09_each_of_the_four_tiers_is_accepted`;
`tests/part2/test_disposition_api.py::test_ac11_the_deadline_runs_from_the_assignment_not_the_detection`;
the report schema [report.schema.json](contract/phase5/report.schema.json).

**The AC-16 trace (M6).** AC-16 traces one event from the breach to the submission-ready report;
its method in `Project Requirements.docx` is a manual trace review. `Project Requirements.docx`
line 295, the Phase 5 demonstration of completion, has the other team run the trace on the
deployed service. Our team performs it instead: M6 is performed by a named member of our team,
not by the other team, under the team's decision of 7 December 2026. Its result is recorded in
the results table of [manual_checks_phase5.md](manual_checks_phase5.md).

**Severity.** Confirmed by the user on 30 November 2026: severity counts as confirmed at the
reviewer's first report request (Phase 5 specification, section 3.1). REQ-12's "when severity
is confirmed" is judged on that reading.

**Does not claim.** The deadline runs from the reviewer's assignment, not from the provider
becoming aware, which differs from Article 73(2), article check row 9. The report shows the
detection time and the determination time side by side. **Q-5, the deadline anchor, assumed by
us, not agreed by the other team:** the deadline keeps counting from the reviewer's first
disposition, the assignment, and the report shows the detection time and the determination time
side by side. We asked on 30 November 2026 ([a8_request.md](contract/phase5/a8_request.md)), there
was no reply by 7 December 2026, and the position takes effect after the end of Wednesday
9 December 2026, Eastern time, if the other team does not object. The qualifiers "serious" and "irreversible" of Article 3(49)
are not in any field name (row 5). With `working_days` set a deadline is longer than the Act's
days (row 10; LIM-15, working days use UTC days). The service sends nothing to an authority
(row 12). Whether a report is usable as an actual submission is a judgment M3 is meant to make.
M3 is performed on the stated assumption that the deadline keeps counting from the assignment
with both times shown, and is redone if the other team answers otherwise.

### A3. Article 12: record-keeping

**Claim.** Every event the monitor handles is recorded in an append-only, hash-chained ledger,
and a change to a recorded entry is detectable.

**Argument.** Each entry's hash covers its content and the previous hash. The database role the
service uses can insert and select only, and a trigger blocks update and delete. A verifier that
uses only the standard library recomputes the chain from an export.

**Evidence.**
`tests/test_verify.py::test_ac06_payload_tamper_is_detected`;
`tests/api/test_export_verify.py::test_ac06_payload_tamper_through_the_api`;
`tests/test_schema_permissions.py::test_app_role_has_insert_and_select_only`;
`tests/test_schema_permissions.py::test_trigger_definition_blocks_update_and_delete_but_not_truncate`;
[ac06_storage_evidence.md](ac06_storage_evidence.md); [verify_ledger.py](../tools/verify_ledger.py).

**Does not claim.** The ledger records the monitor's own events. It is not the inference log of
the monitored AI system that Article 12(1) describes. The manual review of storage permissions
on the deployed database (M7) is not done and is for the deployer. A deleted tail is detected
only against an external chain head (LIM-04). The export shows webhook addresses only as hashes
(LIM-13).

### A4. Article 19: keeping logs for at least six months

**Claim.** An event record is retrievable until six months after it was stored, and its
personal-data fields can then be made permanently unreadable without moving the record in the
chain.

**Argument.** Each event has a `retain_until` six months after detection. Erasure before that
date is refused. After it, the event's data key is destroyed, which makes the sealed fields
unreadable, and the chain still verifies.

**Evidence.**
`tests/records/test_retention.py::test_ac05_retrievable_at_5mo29d`;
`tests/records/test_erasure.py::test_ac18_chain_positions_and_hashes_are_unchanged_and_verify`;
`tests/records/test_erasure.py::test_erasure_before_retain_until_is_409_and_changes_nothing`;
`tests/records/test_personal_data.py::test_a_changed_sealed_value_is_refused`.

**Does not claim.** The six months are tested with a mocked clock, which the requirement calls
a stated testing limitation. "Permanently" needs the database's backups to age out or be
destroyed. The Fly Postgres backup retention is **unknown** until the deployer records it in the
BACKUP row. The after-erasure check on the deployed service (M5) is not done. Clock advances
past 9999-07-01 are refused (LIM-12).

### A5. Logging of views (REQ-14)

**Claim.** A view of an event's detail and a read of its audit trail are logged with the viewer
and the time.

**Evidence.**
`tests/part2/test_disposition_api.py::test_ac15_a_view_by_the_viewer_and_an_edit_by_the_reviewer_are_both_audited`;
[test_audit.py](../tests/api/test_audit.py);
`tests/reports/test_report_storage.py::test_reading_a_stored_report_appends_one_view_per_read`;
`tests/reports/test_report_api.py::test_each_successful_report_read_appends_one_event_viewed`.

**Q-4, assumed by us, not agreed by the other team.** Event lists and the ledger export are not
views of an event record, so they stay unlogged: lists show summaries and the export shows ledger
entries. We asked on 30 November 2026 ([a8_request.md](contract/phase5/a8_request.md)), there was
no reply by 7 December 2026, and the position takes effect after the end of Wednesday 9 December
2026, Eastern time, if the other team does not object. If they object, this position is
withdrawn.

**Report reads, contract row A8.** A report shows the whole event record. Every successful
report read appends EVENT_VIEWED for the reader. This is Part 1 Rule 7, commit 566a910, merged
into our integration branch, `phase6-integration`, on 9 December 2026 through pull request 11.
Row A8 is proposed by us, not agreed by the other team. No reply had been received from the other
team as of 9 December 2026. Rule 7 reaches main only after the end of 9 December 2026, Eastern
time, and only if the other team has not objected; if they object, it is removed by reverting
commit 566a910 before the merge into main. REQ-14 stays partial until the DEPLOY row is recorded
(traceability.md).

## Part B. Cybersecurity

### B1. Roles and keys

**Claim.** Every route except the health probes needs a key, and the key's role decides what the
caller may do. Only reviewers assign severity, generate reports, submit and erase.

**Argument.** Keys are sent as bearer tokens, and the database holds only their SHA-256 digests.
A role matrix is tested against every route.

**Evidence.**
`tests/acceptance/test_ac14_role_matrix.py::test_role_matrix`;
`tests/part2/test_disposition_api.py::test_ac14_non_reviewers_are_denied_on_both_actions`;
[test_auth.py](../tests/part1/test_auth.py).

**Does not claim.** The deployment uses the published test keys. They are in the repository, so
anyone who has read it can call the deployed service as any role. They protect test data only
(LIM-03). A second reviewer exists only when `REVIEWER_2_KEY` is set (LIM-10); the user has said
it is set on the deployment, and no recorded evidence shows it yet. The tester's probes T-03 to
T-07 also pass on a 401 or 403, so their result says nothing about the component behind the
route (LIM-20).

### B2. Ledger tamper evidence and the reset-aware anchor

**Claim.** Altering a ledger entry is detected by a verification pass, a nightly pass and an
external chain-head check.

**Argument.** The nightly verification runs once a UTC day and records its result in
`/healthz`. The chain head is published to a branch the service cannot write, and a daily
workflow compares the live export with it. A test reset starts a new chain on a shared test
deployment, so the check reads the reset count and restarts the series only when the export
verifies, the count has risen and the first entry is newer than the old series.

**Evidence.**
`tests/ledger_ops/test_nightly.py::test_nightly_verify_runs_once_per_utc_day`;
`tests/ledger_ops/test_nightly.py::test_head_regression_is_detected`;
`tests/phase6/test_chain_head.py::test_a_raised_reset_count_on_an_old_chain_is_refused`;
`tests/phase6/test_chain_head.py::test_equal_reset_count_and_a_forged_head_entry_fails_as_today`;
[chain_head.py](../tools/chain_head.py); [operations.md](operations.md).

**Does not claim.** The reset-aware check accepts a restart started by the owner role or by the
public reset route, so an alteration can hide behind a reset on a shared test deployment. Restart
lines are visible and are checked against [bookings.md](evidence/bookings.md). From 23 November to
9 December 2026, scheduled Chain head runs 3 to 18 failed with `anchor: MISMATCH seq=3`, after
the deployment's `reset_count` rose from 0 to 190; run 11 read 190 on 1 December 2026. Run 18
(id 48355990732, 9 December 2026 at 16:59 UTC) logged `reset_count=200` and `version=ea9ecb2`,
and failed at its anchor step like runs 3 to 17. Run 18 is the last run these documents read.
Scheduled run 1 on 22 November 2026 also failed,
with a git error, before the series began. The submitted Phase 5 report said the nightly
chain-head run had not yet been seen. The reset-aware check is on the integration branch and takes effect only after
it is merged into main, because scheduled runs use main. The runs keep failing daily until the
fix is merged into main. The ANCHOR row is not done. The
resets between 22 November 23:24 UTC and 23 November 13:10 UTC are not fully explained (the
first part's decisions file calls the count unexplained).

### B3. Erasure and backups

**Claim.** After retention, a record's personal-data fields are unreadable and cannot be read
back from the service.

**Argument.** Each event has its own AES-256-GCM data key. Erasure destroys that key. The sealed
value stays in the ledger, so the hash and position are unchanged.

**Evidence.**
`tests/records/test_erasure.py::test_ac18_personal_data_is_unreadable_after_erasure`;
`tests/records/test_erasure.py::test_ac18_standalone_verifier_agrees_after_erasure`;
`tests/records/test_personal_data.py::test_one_key_per_event_and_each_event_has_its_own`;
[check_erasure_chain.py](../tools/check_erasure_chain.py).

**Does not claim.** Backups and replicas of the database may hold the key. Retention of the Fly
Postgres backups is unknown, and no backup and restore has been recorded (row BACKUP, not done).
The service does not remove the data from backups. Until the deployer records it, "permanently"
in REQ-16 is not shown for the deployed database.

### B4. The unwrapped data keys

**Claim.** None for confidentiality before retention ends.

**Statement.** The per-event data keys are stored in the database unwrapped, not encrypted under
a master key (LIM-24). Whoever can read the database can read the personal data until the key is
destroyed. REQ-16 asks for unreadability after retention, which key destruction gives, and does
not ask for confidentiality before it. This is left as it is on purpose.

**Evidence.** [personal_data.py](../app/personal_data.py).

### B5. The published test keys and the plain database passwords

**Statement.** The test keys appear in `fly.toml`, `docker-compose.yml`, `tests/conftest.py` and
the CI configuration. The database role passwords in `scripts/deploy-fly.sh` are plain test
values. Neither is a secret. A real deployment would need different keys and passwords, set as
secrets, and this repository does not do that (LIM-03). The values are not copied into this
file.

**Evidence.** [deploy-fly.sh](../scripts/deploy-fly.sh); [operations.md](operations.md).

### B6. The US region

**Statement.** The deployment runs in the Fly region `iad`, which is in the United States, not in
the EU (LIM-14). Whether that is acceptable is for the instructor to rule on. Data on the
deployment is test data only.

**Evidence.** [fly.toml](../fly.toml); [operations.md](operations.md).

### B7. Dependency and CI checks

**Claim.** Every push runs the linter, the formatter check, the strict type checker and the test
suite against PostgreSQL 16. Pushes to main and to the integration branches also run the
integration-marked tests, the acceptance gate and the HTTP runner against the built image.

**Evidence.** [ci.yml](../.github/workflows/ci.yml); [pyproject.toml](../pyproject.toml);
[check_acceptance.py](../tools/check_acceptance.py).

**Does not claim.** No dependency vulnerability scan, no secret scan and no automated dependency
update is configured. Most dependencies are pinned by range, not by lock file. The in-service
suite on the deployed service wipes the shared database and once stopped its Postgres, so it
runs only in a booked window (LIM-16, LIM-17: concurrent traces and resets during a session are
controlled by bookings, [bookings.md](evidence/bookings.md)). A lock wait during a reset
returns a 500 (LIM-23).

## Limitations

LIM-01 to LIM-15 are from the Phase 5 specification, section 1.2. LIM-16 to LIM-25 are named in
the Final Cycle specification only as far as quoted here.

| LIM | Text | Where it bears |
| --- | --- | --- |
| LIM-02 | The deployed commit was not readable. `/healthz` now reports `version` | B2, deployment |
| LIM-03 | Shared test environment, public keys. A booking rule in the operations note | B1, B5, B7 |
| LIM-04 | Truncation and a forged last entry were not detected. The external chain head addresses it | A3, B2 |
| LIM-05 | Reminders go only to webhooks; no named compliance officer | A1 |
| LIM-06 | Delivery is at least once, and a retry can reorder reminders (intended design) | A1 |
| LIM-07 | A triggered reminder is delivered after a revision to NOT_SERIOUS | A2 |
| LIM-08 | No reminder fires while machines are stopped; each fires once, late, on wake | A2 |
| LIM-09 | A reviewer's GET of a flagged event starts the review (agreed behaviour) | A5 |
| LIM-10 | One seeded reviewer; a second, rev-2, only when `REVIEWER_2_KEY` is set | B1 |
| LIM-11 | The in-service suite skips the sink tests. Manual check M1 uses a public receiver | A1 |
| LIM-12 | A clock advance into the last six months of 9999 is refused (bound 9999-07-01) | A4 |
| LIM-13 | The export shows webhook addresses only as `url_sha256` | A3 |
| LIM-14 | Fly region `iad`, not an EU region. For the instructor to rule on | B6 |
| LIM-15 | Working-day deadlines use UTC days | A2 |
| LIM-16 | Concurrent AC-16 traces. Controlled by bookings | B7 |
| LIM-17 | Resets during a session. Controlled by bookings | B7 |
| LIM-20 | Tester probes T-03 to T-07 pass on a 401 or 403 | B1 |
| LIM-23 | A lock wait returns a 500 | B7 |
| LIM-24 | The per-event data keys are unwrapped | B3, B4 |
| LIM-18, LIM-19, LIM-21, LIM-22, LIM-25 | Text not supplied to the agent that wrote this file | none stated |
