# M7 result: AC-06 storage-layer permissions

Check: M7, AC-06 storage-layer write permissions on the deployed database
(`docs/manual_checks_phase5.md`, section M7).

Version: 83071fc, 13 December 2026.

Method: `tools/m7_grants.sql` was run on the deployed database as the application role
`monitor_app`.

Result: **pass**.

- The five insert-only tables (`ledger_entry`, `disposition`, `report`, `report_submission`,
  `ledger_verification_run`) hold INSERT and SELECT only, and each has one trigger that blocks
  UPDATE and DELETE.
- The thirteen mutable tables (`api_key`, `breach_series`, `escalation`, `event`, `harm_field`,
  `metric_sample`, `monitored_system`, `notification`, `notification_delivery`, `record_key`,
  `sweeper_heartbeat`, `threshold_version`, `webhook`) hold INSERT, SELECT and UPDATE and no
  DELETE.
- Migration 0011 is applied on the deployed database.
- Ledger check on the same version: live `GET /v1/ledger/verify` returned `valid` true,
  `entries_checked` 3, `first_mismatch` null; the saved path-S export
  (`../m3/path-s-export.json`) verifies offline with `valid` true, 27 entries, `first_mismatch`
  null.

Limits:

- UPDATE is still held on the thirteen mutable tables. The check treats that as the known
  limitation LIM-26 (`docs/assurance_case.md`), not a failure.
- The raw output of `tools/m7_grants.sql` (`m7-grants.txt` in the M7 steps) is not saved in this
  folder; this file records the result as reported.
- The M7 row of the results table in `docs/manual_checks_phase5.md` is recorded only by the
  deployer, with their name; this file does not fill it.
