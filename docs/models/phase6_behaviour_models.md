# Behaviour models

| | |
| --- | --- |
| Title | Behaviour models: state machine, deadline timeline, report read, outbox, nightly verification, Chain head restart |
| Label | Phase 6 final |
| Date | 12 December 2026 |
| Checked against | main at `ff567f5`; checks rerun at `d517931` on 13 December 2026 |
| Purpose | How the system behaves over time: the event and report state machine (Model 1), the deadline and reminder timeline under assumption Q-5 (Model 3), the report read with Rule 7, the notification outbox and delivery, the nightly verification and the Chain head restart rule. Each is drawn from the code named under it, and the state and tier enumerations are compared with the code by `python docs/models/consistency/check_models.py enums` ([consistency/enums.txt](consistency/enums.txt)). |

Every diagram has its Mermaid source (`.mmd`) beside its `.png` and `.svg`. The Model 3 figure
of Phases 2 to 5 (`model3-timeline-phase4.png`) is a raster image with no source; behaviour 2
recreates it as a text source.

## 1. Event state machine (Model 1)

Source [phase6_state_machine.mmd](phase6_state_machine.mmd); code `app/events.py`,
`app/review.py`, `app/dispositions.py`, `app/deadlines.py`, `app/gaps.py`, `app/reports.py`,
`app/retention.py`.

![Event state machine](phase6_state_machine.png)

The event states are still the four contract states. Phase 2 names map as before:
CLASSIFIED(tier) is DISPOSITIONED, CLOSED_NOT_SERIOUS is CLOSED, REPORT_READY is the report
status ASSEMBLED. DENIED (401, 403) and REJECTED (400, 409) are answers, not states: nothing is
written. Nothing in Phase 6 adds a state or a transition; Rule 7 adds a ledger entry to report
reads (section 3), not a transition.

| Id | From | Trigger and guard | To | Ledger | Test |
| --- | --- | --- | --- | --- | --- |
| T1 | none | `POST /v1/metrics` passes the threshold and no breach series is open for the metric | FLAGGED | EVENT_FLAGGED, NOTIFICATION_REQUESTED (one per notification) | `test_ac07_prefill_fills_the_rights_field_and_leaves_the_others_blank` |
| T2 | FLAGGED (breach) | A REVIEWER's `GET /v1/events/{id}` | UNDER_REVIEW | EVENT_VIEWED, REVIEW_STARTED | `test_a_reviewer_view_moves_flagged_to_under_review`, `test_a_viewer_view_changes_nothing` |
| T3 | FLAGGED or UNDER_REVIEW | Serious tier, all four harm fields CONFIRMED or NOT_APPLICABLE; deadline from this assignment | DISPOSITIONED | DISPOSITION_RECORDED | `test_a_first_disposition_records_contract_example_2`, `test_a_reviewers_view_then_a_disposition_moves_under_review_to_dispositioned` |
| T4 | FLAGGED or UNDER_REVIEW | NOT_SERIOUS with a non-blank rationale, four fields decided; no deadline | CLOSED | DISPOSITION_RECORDED | `test_ac09_not_serious_with_a_rationale_closes_with_no_deadline`, `test_ac09_not_serious_without_a_rationale_is_contract_example_3` |
| T5 | DISPOSITIONED | Revision: stricter or same tier keeps the first anchor; a looser tier needs a rationale | DISPOSITIONED | DISPOSITION_REVISED | `test_ac11_revisions` |
| T6 | DISPOSITIONED | Revision to NOT_SERIOUS with a rationale: deadline cleared, PENDING reminders cancelled | CLOSED | DISPOSITION_REVISED | `test_d2_revisions_into_and_out_of_not_serious` |
| T7 | CLOSED | Revision to a serious tier: deadline from the first anchor; looser than the last serious tier needs a rationale | DISPOSITIONED | DISPOSITION_REVISED | `test_addendum_rule_1` |
| T8 | CLOSED | NOT_SERIOUS again with a rationale | CLOSED | DISPOSITION_REVISED | `test_d2_revisions_into_and_out_of_not_serious` |
| G1 | none | No sample for `gap_timeout_intervals` x `sampling_interval_s` (sweeper or clock advance) | FLAGGED (gap) | GAP_OPENED | `test_ac02_two_missed_intervals_do_not_open_a_gap_and_three_do` |
| G2 | FLAGGED (gap) | The next sample from the system | CLOSED (gap) | GAP_CLOSED | `test_a_gap_event_never_enters_under_review` |
| R1 | none | A REVIEWER's first report read after the disposition row in force | report ASSEMBLED | REPORT_ASSEMBLED, then EVENT_VIEWED | `test_the_first_read_appends_event_viewed_after_report_assembled` |
| R2 | ASSEMBLED | Submission of the current serious report with a matching `json_sha256` | SUBMITTED | REPORT_SUBMITTED | `test_submission_records_reviewer_time_and_hash`, `test_report_status_is_ready_then_submitted` |
| R3 | ASSEMBLED or SUBMITTED | A disposition revision (derived status) | SUPERSEDED or SUBMITTED_SUPERSEDED | DISPOSITION_REVISED | `test_a_revision_creates_a_new_report_version`, `test_a_superseded_unsubmitted_report_is_superseded` |
| ERASED | any | `POST /v1/events/{id}/erasure` after `retain_until` (marker `event.erased_at`, not a state) | unchanged | RECORD_ERASED | `test_ac18_personal_data_is_unreadable_after_erasure` |

A gap event never enters UNDER_REVIEW and cannot be dispositioned (409 `EVENT_NOT_REVIEWABLE`).
A breach on the metric of a CLOSED event opens a new event. An erased event that was never
disposed stays FLAGGED or UNDER_REVIEW for good, because every disposition on it is refused
with 409 `ALREADY_ERASED` (`docs/operations.md` item 6).

## 2. Deadline timeline under Q-5 (Model 3)

Source [phase6_deadline_timeline.mmd](phase6_deadline_timeline.mmd); code `app/deadlines.py`
(`compute`, `TIER_DAYS`), `app/escalations.py` (`instant`), `app/ops.py` (A6, A7).

![Deadline timeline](phase6_deadline_timeline.png)

**Q-5, assumed by us, not agreed by the other team:** the deadline counts from the reviewer's
first disposition (the assignment, `anchor_at`), not from detection, and the report shows the
detection time and the determination time side by side. The timeline is contract example 2:
detected 27 September 2026 10:05 UTC, OTHER_SERIOUS assigned at 10:12, so the deadline is
`anchor_at` + 15 calendar days = 12 October 10:12. Each reminder is due at
`anchor + ceil((deadline - anchor) x pct / 100)`: 50 percent at 4 October 22:12, 80 percent at
9 October 10:12, 100 percent at the deadline. Alert A7 holds in the 24 hours
(`ALERT_DEADLINE_WARNING_HOURS`) before the deadline and A6 after it, while no submitted report
is bound to the latest disposition. These instants are recomputed from the code by the `enums`
check.

| Rule | Code | Tests |
| --- | --- | --- |
| Days per tier: CRITICAL_INFRASTRUCTURE_OR_WIDESPREAD 2, DEATH 10, OTHER_SERIOUS 15, NOT_SERIOUS none | `deadlines.TIER_DAYS` | `test_ac09_each_of_the_four_tiers_is_accepted`, `test_not_serious_never_has_a_deadline` |
| Counted from the first assignment, never from detection (Q-5) | `deadlines.compute` | `test_ac11_the_deadline_runs_from_the_assignment_not_the_detection` |
| A stricter tier keeps the anchor; a longer window needs a rationale | `deadlines.extends_deadline` | `test_a_stricter_tier_from_the_same_anchor_is_always_the_minimum`, `test_only_a_longer_window_needs_a_rationale` |
| Each of 50, 80 and 100 percent fires once, never at 49, 79 or 99 | `escalations.instant`, `fire_due` | `test_ac12_fires_at_50_80_100_and_not_at_49_79_99`, `test_no_duplicates_after_further_passes` |
| A submitted current report clears A6 and A7 and does not stop reminders | `ops.current_alerts` | `test_alert_deadline_passed_without_submission` |
| Working days use UTC days (LIM-15) | `deadlines.compute` with `working_days` | `test_working_days_with_holidays` |

Before a classification the console shows "the legal window may already be running" from
`detected_at`; that indicator is only in the console and no one has observed it as a reviewer
sees it (LIM-30).

## 3. Report read with Rule 7

Source [phase6_report_read.mmd](phase6_report_read.mmd); code `app/api/report_routes.py`,
`app/reports.py` (`assemble_or_get`, `get_by_id`), `app/audit.py`, `app/ledger/service.py`.

![Report read](phase6_report_read.png)

Phase 6 Part 1 Rule 7 (contract row A8, **proposed by us, not agreed; no objection was received
by the deadline; kept at the team's decision on 10 December 2026**) reverses Phase 5 decision
D19: every successful `GET /v1/events/{event_id}/report` (JSON or PDF) and every successful
`GET /v1/reports/{report_id}` appends one EVENT_VIEWED for the event and the caller, in the
read's transaction, after REPORT_ASSEMBLED on a first read. Refused reads and the listing append
nothing. The append takes the ledger advisory lock and holds it to the commit, so concurrent
reads serialize, and a wait longer than `LOCK_TIMEOUT` (5 s on Fly and in compose) gives 500.
Rule 7 is in main at `ff567f5`; the Chain head run of 12 December 2026 recorded the deployed
`app_version` as `83071fc`, whose service code main shares (section 5 of the deployment model, "Deployed version").

| Behaviour | Tests |
| --- | --- |
| One EVENT_VIEWED per successful read | `test_each_successful_report_read_appends_one_event_viewed`, `test_reading_a_stored_report_appends_one_view_per_read` |
| First read: REPORT_ASSEMBLED then EVENT_VIEWED, one transaction | `test_the_first_read_appends_event_viewed_after_report_assembled` |
| By id: EVENT_VIEWED for the report's event | `test_a_read_by_id_appends_one_event_viewed_for_its_event` |
| Refused reads and the listing append nothing | `test_a_refused_report_read_appends_nothing`, `test_the_report_listing_appends_nothing` |
| Concurrent first reads assemble one report | `test_concurrent_first_requests_assemble_one_report` |

## 4. Notification outbox and delivery

Source [phase6_notification_outbox.mmd](phase6_notification_outbox.mmd); code
`app/escalations.py`, `app/notifications.py`, `app/webhooks.py`, `app/worker.py`.

![Notification outbox](phase6_notification_outbox.png)

A flag (breach or gap) or a fired reminder writes one `notification` row, one NOTIFICATION_REQUESTED entry and one
`notification_delivery` row per webhook whose `event_types` include the notification type, in
the same transaction as its ledger entry (the outbox). The worker's delivery pass (every
`DELIVERY_POLL_SECONDS`, 5 s) claims due PENDING rows with a lease and posts the body with a
5 s timeout. A 2xx answer appends NOTIFICATION_DELIVERED with `latency_seconds` (delivery time
minus the event's `received_at`, or minus the reminder's `due_at`, on the application clock) and
`within_bound` (`latency_seconds <= NOTIFY_MAX_DELAY_SECONDS`, 900). Failed attempts retry after
10, 30, 60, 120 and 300 s; the sixth failure appends NOTIFICATION_FAILED. Delivery is at least
once and a retry can reorder reminders (LIM-06). A notification with no matching webhook gets no
delivery row and raises no alert (LIM-29). No reminder fires while machines are stopped; each
fires once, late, on wake (LIM-08).

| Id | Behaviour | Tests |
| --- | --- | --- |
| E1 to E5 | Plan, move, fire, cancel, re-plan; SENT rows never change | `test_not_serious_cancels_only_unsent_rows_and_a_reopen_does_not_resend`, `test_anchor_at_never_changes_on_a_replan` |
| N3 | Delivery records an integer latency and a boolean bound | `test_delivery_appends_delivered_with_integer_latency_and_boolean_bound`, `test_within_bound_compares_latency_with_the_configured_bound` |
| N2, N4 | Retries and the final failure | `test_ac04_a_slow_receiver_with_a_low_bound_is_not_within_bound` |
| Body | The reminder body shape | `test_the_reminder_body_is_the_pinned_shape` |

## 5. Nightly verification

Source [phase6_nightly_verification.mmd](phase6_nightly_verification.mmd); code
`app/ledger_ops.py` (`nightly_due`, `run_verification`, `projection_check`), `app/reports.py`
(`verify_stored`), `app/ops.py`, `app/worker.py`.

![Nightly verification](phase6_nightly_verification.png)

Once per wall-clock UTC day from `NIGHTLY_VERIFY_HOUR_UTC` (default 2), the worker runs a
verification under its own advisory lock (never the ledger's append lock) in one REPEATABLE READ,
READ ONLY snapshot: the hash chain, the head check against the previous run (FIRST_RUN, OK or
REGRESSED), the projection check and the report byte check. The run is inserted into
`ledger_verification_run`, never into the ledger. A failing run logs one
`alert: code=LEDGER_INTEGRITY` line, and the alert step raises A1 while it is the latest run.
A manual run (`POST /v1/ledger/verifications`) does the same with trigger MANUAL.

| Behaviour | Tests |
| --- | --- |
| A nightly run is recorded and valid | `test_nightly_verify_records_a_valid_run` |
| Once per UTC day | `test_nightly_verify_runs_once_per_utc_day` |
| A payload edit is found (Model 5 Ex-5) | `test_model5_ex5_nightly_verify_finds_a_payload_edit` |
| A shorter chain is REGRESSED | `test_head_regression_is_detected` |
| Edited event state and deadline are projection mismatches | `test_projection_check_finds_an_edited_event_state`, `test_projection_check_finds_an_edited_deadline` |
| Changed report bytes are found | `test_tampered_report_bytes_are_found_by_the_nightly_check` |

## 6. Chain head restart rule

Source [phase6_chain_head_restart.mmd](phase6_chain_head_restart.mmd); code
`.github/workflows/chain-head.yml`, `tools/chain_head.py`, `tools/verify_ledger.py`.

![Chain head restart rule](phase6_chain_head_restart.png)

A test reset (`POST /v1/test/reset` or a harness setup) empties the ledger and adds one to
`reset_count`, so the anchored head disappears. The workflow reads `/healthz`, the export and
`/healthz` again; `tools/chain_head.py` then applies Rules 1 to 6 of Phase 6 Part 1. Only a
raised `reset_count` with an export that verifies and an entry 1 newer than the last head's
`taken_at` restarts the series, and the restart is trusted only when a booked window in
`docs/evidence/bookings.md` covers it. **Observed on the `chain-heads` branch:** commit
`adc1f55`, run 49010509433 (scheduled, on main `ff567f5`, 12 December 2026 18:32 UTC, result
success), appended a restart line from `reset_count` 0 to 200 and a head line with
`app_version` `83071fc`, seq 3, `reset_count` 200.

| Rule | Tests |
| --- | --- |
| 1: readings must be equal integers | `test_readings_that_differ_fail_and_leave_the_heads_file_unchanged`, `test_an_unusable_healthz_reading_fails_and_appends_nothing` |
| 3: equal count, anchor check as before | `test_equal_reset_count_and_the_head_entry_present_passes`, `test_equal_reset_count_and_a_forged_head_entry_fails_as_today` |
| 4: raised count restarts only with a newer entry 1 | `test_a_raised_reset_count_with_a_newer_entry_1_restarts_the_series`, `test_a_raised_reset_count_on_an_old_chain_is_refused` |
| 5: lower count fails | `test_a_lower_reset_count_fails` |
| 6: no head line, a new series only by hand | `test_a_heads_file_with_no_head_line_fails_in_anchor_mode`, `test_new_series_mode_needs_a_reason` |

## 7. Enumerations (checked against the code)

| Name | Values | Code |
| --- | --- | --- |
| Event state | FLAGGED, UNDER_REVIEW, DISPOSITIONED, CLOSED | `app/events.py` `STATES` |
| Event type | threshold_breach, monitoring_gap | `app/events.py` `TYPES` |
| Tier | DEATH, CRITICAL_INFRASTRUCTURE_OR_WIDESPREAD, OTHER_SERIOUS, NOT_SERIOUS | `app/deadlines.py` `TIERS` |
| Tier days | CRITICAL_INFRASTRUCTURE_OR_WIDESPREAD=2, DEATH=10, OTHER_SERIOUS=15 | `app/deadlines.py` `TIER_DAYS` |
| Harm field status | PREFILLED_PENDING_CONFIRMATION, CONFIRMED, NOT_APPLICABLE | `app/review.py` `STATUSES` |
| Escalation status | PENDING, SENT, CANCELLED | `migrations/versions/0007_escalations.py` |
| Delivery status | PENDING, DELIVERED, FAILED | `migrations/versions/0004_notifications.py` |
| Notification type | flag_notification, reminder | `app/webhooks.py` `NOTIFICATION_TYPES` |
| Retry delays (s) | 10, 30, 60, 120, 300 | `app/notifications.py` `RETRY_DELAYS_SECONDS` |
| Report status | ASSEMBLED, SUBMITTED, SUPERSEDED, SUBMITTED_SUPERSEDED | `app/reports.py` `listing` |
| Report kind | SERIOUS_INCIDENT, NOT_SERIOUS_CLOSURE | `app/reports.py` |
| Verification trigger | NIGHTLY, MANUAL | `app/ledger_ops.py` `TRIGGERS` |
| Head check | FIRST_RUN, OK, REGRESSED | `app/ledger_ops.py` `_head_check` |
| Ledger entry type | AUDIT_VIEWED, DISPOSITION_RECORDED, DISPOSITION_REVISED, EVENT_FLAGGED, EVENT_VIEWED, GAP_CLOSED, GAP_OPENED, NOTIFICATION_DELIVERED, NOTIFICATION_FAILED, NOTIFICATION_REQUESTED, RECORD_ERASED, REMINDER_TRIGGERED, REPORT_ASSEMBLED, REPORT_SUBMITTED, REVIEW_STARTED, SEED, WEBHOOK_REGISTERED | `app/ledger/canonical.py` `ENTRY_TYPES` |
| Projected entry types | EVENT_FLAGGED, GAP_OPENED, GAP_CLOSED, REVIEW_STARTED, DISPOSITION_RECORDED, DISPOSITION_REVISED, REPORT_ASSEMBLED | `app/ledger_ops.py` `PROJECTED_TYPES` |
