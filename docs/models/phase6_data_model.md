# Data model

| | |
| --- | --- |
| Title | Data model: every table at migration head 0011 |
| Label | Phase 6 final |
| Date | 12 December 2026 |
| Checked against | main at `ff567f5`; checks rerun at `d517931` on 13 December 2026 |
| Purpose | Every table at head 0011 with its columns, keys, constraints, indexes and triggers, and the application role's grants; what each table holds and which rows are insert-only or mutable. Replaces the two-file schema of Phase 4 and Phase 5 (`model2-data-schema-phase4.mmd` plus `model2-data-schema-phase5.mmd`) with one diagram of all 21 tables. |

Diagram: [phase6_data_schema.mmd](phase6_data_schema.mmd) (source),
[phase6_data_schema.png](phase6_data_schema.png), [phase6_data_schema.svg](phase6_data_schema.svg).
Solid lines are foreign keys; dashed lines are references with no foreign key, as in the Phase 4
diagram.

![Data model at head 0011](phase6_data_schema.png)

**How this was written and checked.** The table below was written from a local PostgreSQL 16
database migrated from empty to head 0011 with `alembic upgrade head` (owner `monitor_owner`,
application role `monitor_app`, the roles of `tests/sql/bootstrap_roles.sql`). The check
`python docs/models/consistency/check_models.py schema` reads the same catalog again and compares
every table, column, constraint and index name, trigger and grant with this table; its output and
the raw catalog dump are in [consistency/schema.txt](consistency/schema.txt) and
[consistency/schema_at_head.txt](consistency/schema_at_head.txt). It was not run against the
deployed database (M7 is for the deployer).

## 1. Tables

| Table | Migration | Columns | Keys, constraints and indexes | Triggers | Application role grants |
| --- | --- | --- | --- | --- | --- |
| `api_key` | 0001 | `key_hash`, `role`, `actor_id`, `system_id` | `api_key_pkey`, `ck_api_key_role`, `ck_api_key_system_binding` | none | INSERT, SELECT, UPDATE |
| `breach_series` | 0003 | `series_id`, `system_id`, `metric_name`, `event_id`, `opened_at`, `closed_at`, `occurrence_count` | `breach_series_pkey`, `ck_breach_series_occurrence_count`, `uq_breach_series_one_open_per_metric` | none | INSERT, SELECT, UPDATE |
| `clock_state` | 0001 | `singleton`, `offset_seconds` | `ck_clock_state_single_row`, `clock_state_pkey` | none | SELECT |
| `disposition` | 0006 | `disposition_id`, `event_id`, `seq_in_event`, `tier`, `rationale`, `reviewer_id`, `assigned_at`, `anchor_at`, `calendar`, `deadline_utc`, `supersedes_id` | `ck_disposition_deadline`, `ck_disposition_not_serious_rationale`, `ck_disposition_rationale_not_empty`, `ck_disposition_seq_positive`, `ck_disposition_supersedes`, `ck_disposition_tier`, `disposition_pkey`, `fk_disposition_event`, `fk_disposition_supersedes`, `uq_disposition_event_seq`, `uq_disposition_supersedes` | `disposition_block_update_delete` | INSERT, SELECT |
| `escalation` | 0007 | `event_id`, `pct`, `status`, `due_at`, `anchor_at`, `tier`, `deadline_utc`, `notification_id`, `sent_at`, `cancelled_at`, `updated_at` | `ck_escalation_cancelled`, `ck_escalation_pct`, `ck_escalation_sent`, `ck_escalation_status`, `escalation_pkey`, `fk_escalation_event`, `ix_escalation_due`, `uq_escalation_notification` | none | INSERT, SELECT, UPDATE |
| `event` | 0003 (erased_at 0009) | `event_id`, `system_id`, `type`, `metric_name`, `observed_value`, `threshold_value`, `threshold_version_id`, `detected_at`, `received_at`, `state`, `deadline_utc`, `evidence_bundle`, `evidence_sha256`, `retain_until`, `erased_at` | `ck_event_state`, `event_pkey`, `ix_event_detected_at_event_id`, `uq_event_one_open_gap_per_system` | none | INSERT, SELECT, UPDATE |
| `harm_context` | 0005 | `system_id`, `field_key`, `context_text` | `ck_harm_context_field_key`, `fk_harm_context_system`, `harm_context_pkey` | none | SELECT |
| `harm_field` | 0003 (prefill_evidence 0005) | `event_id`, `field_key`, `status`, `evidence`, `confirmed_by`, `confirmed_at`, `prefill_evidence` | `ck_harm_field_status`, `harm_field_pkey` | none | INSERT, SELECT, UPDATE |
| `ledger_entry` | 0002 | `seq`, `entry_type`, `actor_id`, `subject_id`, `payload`, `recorded_at`, `prev_hash`, `hash` | `ck_ledger_entry_hash_hex`, `ck_ledger_entry_payload_object`, `ck_ledger_entry_prev_hash_hex`, `ck_ledger_entry_recorded_at`, `ck_ledger_entry_seq_positive`, `ix_ledger_entry_subject_seq`, `ledger_entry_pkey`, `uq_ledger_entry_prev_hash` | `ledger_entry_block_update_delete` | INSERT, SELECT |
| `ledger_verification_run` | 0010 | `run_id`, `trigger`, `started_at`, `finished_at`, `valid`, `entries_checked`, `first_mismatch`, `head_seq`, `head_hash`, `head_check`, `projection_mismatches`, `report_mismatches` | `ck_lvr_head`, `ck_lvr_head_check`, `ck_lvr_trigger`, `ledger_verification_run_pkey`, `uq_ledger_verification_run_one_nightly_per_utc_date` | `ledger_verification_run_block_update_delete` | INSERT, SELECT |
| `metric_sample` | 0003 | `sample_id`, `system_id`, `metric_name`, `metric_type`, `value`, `timestamp`, `received_at`, `event_id` | `ck_metric_sample_metric_type`, `metric_sample_pkey`, `uq_metric_sample_identity` | none | INSERT, SELECT, UPDATE |
| `monitored_system` | 0001 | `system_id`, `sampling_interval_s`, `gap_timeout_intervals`, `last_received_at` | `monitored_system_pkey` | none | INSERT, SELECT, UPDATE |
| `notification` | 0004 (escalation_pct 0007) | `notification_id`, `event_id`, `notification_type`, `created_at`, `escalation_pct` | `ck_notification_escalation_pct`, `fk_notification_event`, `notification_pkey`, `uq_notification_flag`, `uq_notification_reminder` | none | INSERT, SELECT, UPDATE |
| `notification_delivery` | 0004 | `notification_id`, `webhook_id`, `status`, `attempt_count`, `next_attempt_at`, `lease_until`, `delivered_at`, `last_status` | `ck_notification_delivery_attempts`, `ck_notification_delivery_status`, `ix_notification_delivery_due`, `notification_delivery_notification_id_fkey`, `notification_delivery_pkey`, `notification_delivery_webhook_id_fkey` | none | INSERT, SELECT, UPDATE |
| `platform_counter` | 0010 | `singleton`, `reset_count` | `ck_platform_counter_single_row`, `platform_counter_pkey` | none | SELECT |
| `record_key` | 0009 | `subject_id`, `data_key`, `created_at`, `destroyed_at` | `ck_record_key_destroyed`, `ck_record_key_length`, `record_key_pkey` | none | INSERT, SELECT, UPDATE |
| `report` | 0008 | `report_id`, `event_id`, `report_version`, `disposition_id`, `report_kind`, `schema_version`, `json_bytes`, `pdf_bytes`, `json_sha256`, `pdf_sha256`, `assembled_at`, `assembled_by` | `ck_report_json_sha256`, `ck_report_kind`, `ck_report_pdf_sha256`, `ck_report_version_positive`, `fk_report_disposition`, `fk_report_event`, `report_pkey`, `uq_report_disposition`, `uq_report_event_version` | `report_block_update_delete` | INSERT, SELECT |
| `report_submission` | 0008 | `submission_id`, `report_id`, `event_id`, `submitted_by`, `submitted_at`, `submission_kind`, `report_type`, `expected_next_report_date`, `authority_reference` | `ck_report_submission_kind`, `ck_report_submission_type`, `fk_report_submission_event`, `fk_report_submission_report`, `ix_report_submission_event`, `report_submission_pkey`, `uq_report_submission_report` | `report_submission_block_update_delete` | INSERT, SELECT |
| `sweeper_heartbeat` | 0001 | `singleton`, `last_ran_at` | `ck_sweeper_heartbeat_single_row`, `sweeper_heartbeat_pkey` | none | INSERT, SELECT, UPDATE |
| `threshold_version` | 0001 | `threshold_version_id`, `system_id`, `metric_name`, `metric_type`, `comparator`, `limit_value`, `version`, `valid_from` | `ck_threshold_version_comparator`, `ck_threshold_version_metric_type`, `threshold_version_pkey`, `uq_threshold_version_version` | none | INSERT, SELECT, UPDATE |
| `webhook` | 0004 | `webhook_id`, `url`, `event_types`, `created_at` | `ck_webhook_event_types`, `webhook_pkey` | none | INSERT, SELECT, UPDATE |

`alembic_version` (one row, `version_num` `0011`) is Alembic's own table and is left out.

## 2. What each group of tables holds

| Group | Tables | Holds | Written by |
| --- | --- | --- | --- |
| Platform | `monitored_system`, `threshold_version`, `api_key`, `clock_state`, `sweeper_heartbeat`, `platform_counter` | The monitored system and its sampling interval, thresholds, key digests and roles, the simulated clock offset, the sweeper heartbeat, `reset_count` | Seed and reset (owner); the sweeper heartbeat and `last_received_at` (application role) |
| Detection | `metric_sample`, `breach_series`, `event` | Samples with `received_at`, open breach series, events with state, deadline, evidence bundle, `retain_until`, `erased_at` | Ingestion, sweeper, review, dispositions, erasure |
| Review | `harm_context`, `harm_field` | Per-system context text for the pre-fill; the four harm fields of each event | Seed (context); review and dispositions |
| Dispositions | `disposition` | One row per decision; a revision is a new row with `supersedes_id` | Dispositions |
| Reminders and outbox | `escalation`, `notification`, `webhook`, `notification_delivery` | The 50/80/100 percent plan, the outbox, registered webhooks, one delivery per notification and webhook | Dispositions, escalations, ingestion, sweeper, worker |
| Reports | `report`, `report_submission` | Sealed JSON and PDF bytes with their SHA-256; manual submission records | Reports |
| Records | `record_key` | One AES-256-GCM key per event; `data_key` null once destroyed | The first seal of a value of the event, by a disposition or a report (create); erasure (destroy) |
| Ledger | `ledger_entry`, `ledger_verification_run` | The hash chain; the result of each verification run | `ledger.append`; `ledger_ops.run_verification` |

## 3. Insert-only and mutable rows

- **Insert-only (5 tables):** `ledger_entry`, `disposition`, `report`, `report_submission`,
  `ledger_verification_run`. The application role holds INSERT and SELECT only, and a
  statement-level `BEFORE UPDATE OR DELETE` trigger raises an exception for every role, the
  owner included, until the owner disables it. TRUNCATE is not blocked by the trigger, and only
  the owner may run it (reset). Tests: `tests/test_schema_permissions.py`,
  `tests/platform5/test_phase5_schema.py::test_phase5_tables_and_grants`.
- **Read-only to the application role (3 tables):** `clock_state`, `harm_context`,
  `platform_counter` (SELECT only); the owner writes them.
- **Mutable (13 tables):** the application role holds SELECT, INSERT and UPDATE on `api_key`,
  `breach_series`, `escalation`, `event`, `harm_field`, `metric_sample`, `monitored_system`,
  `notification`, `notification_delivery`, `record_key`, `sweeper_heartbeat`,
  `threshold_version` and `webhook`. Migration 0011 revoked DELETE on twelve of them (all but
  `record_key`, where the role never held DELETE), so the application role holds DELETE on no
  table (`tests/records/test_revoke_delete.py::test_the_application_role_holds_delete_on_no_table`).
  UPDATE is still held: LIM-26 in [assurance_case.md](../assurance_case.md).
- **Personal data.** The disposition rationale, the ledger payloads that carry it and the report
  bytes are stored sealed (`pd1:` prefix) under the event's `record_key`; `harm_field.evidence`
  is stored plain and set to null by erasure. A webhook URL is stored plain in `webhook.url`;
  the ledger keeps only `url_sha256` (row Δ8).

## 4. Relationships without a foreign key

As in Phase 4: `metric_sample.system_id`, `event.system_id` and `threshold_version.system_id` name
a `monitored_system` row; `harm_field.event_id` (four rows per event), `metric_sample.event_id`,
`breach_series.event_id`, `ledger_entry.subject_id` and `record_key.subject_id` name an event;
`event.threshold_version_id` names a threshold version; `escalation.notification_id` names a
notification. None has a foreign key, so the database does not stop a dangling id.

## 5. Changes since the Phase 5 model

| Change | Source |
| --- | --- |
| No table or column was added after migration 0010. | `migrations/versions` |
| Migration 0011 revokes DELETE from the application role on twelve tables. | `0011_revoke_delete.py`; `tests/records/test_revoke_delete.py` |
| The Phase 5 diagram drew only the Phase 5 tables; the full schema needed both files. This model draws all 21. | this file |
| `notification.escalation_pct` (0007), `harm_field.prefill_evidence` (0005) and `event.erased_at` (0009) are drawn in place. | catalog dump |
