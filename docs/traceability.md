# Traceability matrix

Complete, performed by an AI agent means an AI agent did the manual check. Whether that satisfies the criterion's wording on manual checks awaits the instructor's ruling.

Built by `tools/build_traceability.py` from the tests named in
`tools/check_acceptance.py`, the results table of `docs/manual_checks_phase5.md` and the
tables in the tool. Do not edit it by hand: a CI test fails when this file differs from a
fresh build. Whoever records a result rebuilds it in the same commit.

Statuses: complete on automated evidence; complete, performed by a person; complete,
performed by an AI agent; partial. A manual half counts only with a Person, a date, a
service version, an evidence file and the result pass in the results table. A check
recorded as fail is never complete: its status stays partial, and the text after the
status begins with failed and names the check and its evidence file.
AC-09 also needs the results row M2 panels: M2 passes only when both of its halves pass.
A known limitation keeps a status partial whatever the results table says. The team
decided on 10 December 2026 to state these as known limitations; they are listed in
`docs/assurance_case.md` (LIM-26 to LIM-30) and in `docs/phase6/part4_decisions.md`.

The REQ-to-AC map is the one in `Project Requirements.docx`: each criterion's heading
there names its requirements. AC-16 names eight, so those requirements also wait for M6.

## Acceptance criteria

| AC | REQ | Code files | Test files | Manual check | Evidence file | Status |
| --- | --- | --- | --- | --- | --- | --- |
| AC-01 | REQ-01 | app/ingestion.py<br>app/api/ingestion_routes.py<br>tools/emit_metrics.py | tests/part1/test_ingestion.py | none (automated) | none | complete on automated evidence |
| AC-02 | REQ-02 | app/gaps.py<br>app/worker.py<br>app/notifications.py | tests/worker/test_gaps.py<br>tests/worker/test_worker_system.py | M1 | docs/evidence/2026-12-13-83071fc/m1/result.md | partial. Known limitation: a notification with no matching webhook gets no delivery and raises no alert, because alert A4 reads only PENDING delivery rows (LIM-29) |
| AC-03 | REQ-03 | app/ingestion.py<br>app/api/ingestion_routes.py | tests/part1/test_ingestion.py | none (automated) | none | complete on automated evidence |
| AC-04 | REQ-04 | app/notifications.py<br>app/webhooks.py<br>app/api/webhook_routes.py | tests/worker/test_notifications.py | none (automated) | none | partial. Known limitation: the retest at a 5 minute bound checks only the within_bound label on a latency the test sets; no test measures a delivery against that bound (LIM-28); a notification with no matching webhook gets no delivery and raises no alert, because alert A4 reads only PENDING delivery rows (LIM-29) |
| AC-05 | REQ-05 | app/retention.py | tests/records/test_erasure.py<br>tests/records/test_retention.py | none (automated) | none | complete on automated evidence |
| AC-06 | REQ-06 | app/ledger/canonical.py<br>app/ledger/service.py<br>app/ledger/verify.py<br>app/ledger_ops.py<br>tools/verify_ledger.py<br>tools/chain_head.py<br>tools/m7_grants.sql | tests/api/test_export_verify.py<br>tests/ledger_ops/test_nightly.py<br>tests/reports/test_report_storage.py<br>tests/test_schema_permissions.py<br>tests/test_verify.py | M7 | none | partial. Known limitation: direct UPDATEs of event, harm_field and metric_sample rows by the application role, and of disposition rows by the database owner with the blocking trigger disabled, can pass the hash-chain check and the projection check (LIM-26, LIM-27). Missing: M7: Person, Date, Service version, Evidence file, Result pass |
| AC-07 | REQ-07 | app/review.py<br>app/evidence.py | tests/part1/test_review_decisions.py<br>tests/part1/test_review_integration.py<br>tests/part1/test_review_prefill.py | M4 | docs/evidence/2026-12-13-83071fc/m4/result.md | complete, performed by an AI agent |
| AC-08 | REQ-08a | app/api/report_routes.py<br>app/reports.py | tests/part2/test_disposition_api.py | none (automated) | none | complete on automated evidence |
| AC-09 | REQ-08b | app/dispositions.py<br>app/api/disposition_routes.py | tests/part2/test_disposition_api.py<br>tests/part2/test_disposition_integration.py | M2 | none | partial. Missing: M2: Person, Date, Service version, Evidence file, Result pass; M2 panels: Person, Date, Service version, Evidence file, Result pass |
| AC-10 | REQ-09 | app/dispositions.py | tests/part2/test_disposition_api.py<br>tests/part2/test_disposition_schema.py | none (automated) | none | complete on automated evidence |
| AC-11 | REQ-10 | app/deadlines.py<br>app/dispositions.py | tests/part2/test_deadlines.py<br>tests/part2/test_disposition_api.py | none (automated) | none | complete on automated evidence |
| AC-12 | REQ-11 | app/escalations.py | tests/part3/test_escalations.py<br>tests/part3/test_escalations_integration.py | none (automated) | none | complete on automated evidence |
| AC-13 | REQ-12 | app/reports.py<br>app/report_template.py<br>app/report_render.py<br>app/api/report_routes.py<br>docs/contract/phase5/report.schema.json | tests/reports/test_report_schema.py<br>tests/reports/test_report_storage.py | M3 | none | partial. Missing: M3: Person, Date, Service version, Evidence file, Result pass |
| AC-14 | REQ-13 | app/auth.py<br>app/api/disposition_routes.py<br>app/api/report_routes.py | tests/part2/test_disposition_api.py<br>tests/reports/test_report_api.py<br>tests/reports/test_submission.py | none (automated) | none | complete on automated evidence |
| AC-15 | REQ-14 | app/audit.py<br>app/ledger/service.py | tests/api/test_audit.py<br>tests/part1/test_review_start.py<br>tests/part2/test_disposition_api.py | none (automated) | none | complete on automated evidence |
| AC-16 | REQ-03, REQ-04, REQ-07, REQ-08a, REQ-08b, REQ-09, REQ-10, REQ-12 | tools/demo_phase5.py<br>app/reports.py<br>app/dispositions.py | tests/platform5/test_ac16_in_process.py | M6 | none | partial. Missing: M6: Person, Date, Service version, Evidence file, Result pass |
| AC-17 | REQ-15 | app/deadlines.py<br>app/review.py | tests/part1/test_review_detail.py<br>tests/part1/test_review_integration.py | none (automated) | none | complete on automated evidence |
| AC-18 | REQ-16 | app/retention.py<br>app/personal_data.py<br>app/api/erasure_routes.py<br>tools/check_erasure_chain.py | tests/records/test_erasure.py | M5 | docs/evidence/2026-12-13-83071fc/m5/result.md | complete, performed by an AI agent |

## Requirements

| REQ | Criteria | Code files | Test files | Manual checks | Evidence file | Status |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-01 | AC-01 | app/api/ingestion_routes.py<br>app/ingestion.py<br>tools/emit_metrics.py | tests/part1/test_ingestion.py | none | none | complete on automated evidence |
| REQ-02 | AC-02 | app/gaps.py<br>app/notifications.py<br>app/worker.py | tests/worker/test_gaps.py<br>tests/worker/test_worker_system.py | M1 | docs/evidence/2026-12-13-83071fc/m1/result.md | partial. Known limitation: AC-02: a notification with no matching webhook gets no delivery and raises no alert, because alert A4 reads only PENDING delivery rows (LIM-29) |
| REQ-03 | AC-03<br>AC-16 | app/api/ingestion_routes.py<br>app/dispositions.py<br>app/ingestion.py<br>app/reports.py<br>tools/demo_phase5.py | tests/part1/test_ingestion.py<br>tests/platform5/test_ac16_in_process.py | M6 | none | partial. Missing: AC-16 M6: Person, Date, Service version, Evidence file, Result pass |
| REQ-04 | AC-04<br>AC-16 | app/api/webhook_routes.py<br>app/dispositions.py<br>app/notifications.py<br>app/reports.py<br>app/webhooks.py<br>tools/demo_phase5.py | tests/platform5/test_ac16_in_process.py<br>tests/worker/test_notifications.py | M6 | none | partial. Known limitation: AC-04: the retest at a 5 minute bound checks only the within_bound label on a latency the test sets; no test measures a delivery against that bound (LIM-28); AC-04: a notification with no matching webhook gets no delivery and raises no alert, because alert A4 reads only PENDING delivery rows (LIM-29). Missing: AC-16 M6: Person, Date, Service version, Evidence file, Result pass |
| REQ-05 | AC-05 | app/retention.py | tests/records/test_erasure.py<br>tests/records/test_retention.py | none | none | complete on automated evidence |
| REQ-06 | AC-06 | .github/workflows/chain-head.yml<br>app/ledger/canonical.py<br>app/ledger/service.py<br>app/ledger/verify.py<br>app/ledger_ops.py<br>tools/chain_head.py<br>tools/m7_grants.sql<br>tools/verify_ledger.py | tests/api/test_export_verify.py<br>tests/ledger_ops/test_nightly.py<br>tests/reports/test_report_storage.py<br>tests/test_schema_permissions.py<br>tests/test_verify.py | M7<br>ANCHOR | none | partial. Known limitation: AC-06: direct UPDATEs of event, harm_field and metric_sample rows by the application role, and of disposition rows by the database owner with the blocking trigger disabled, can pass the hash-chain check and the projection check (LIM-26, LIM-27). Missing: AC-06 M7: Person, Date, Service version, Evidence file, Result pass; ANCHOR: Person, Date, Service version, Evidence file, Result pass |
| REQ-07 | AC-07<br>AC-16 | app/dispositions.py<br>app/evidence.py<br>app/reports.py<br>app/review.py<br>tools/demo_phase5.py | tests/part1/test_review_decisions.py<br>tests/part1/test_review_integration.py<br>tests/part1/test_review_prefill.py<br>tests/platform5/test_ac16_in_process.py | M4<br>M6 | docs/evidence/2026-12-13-83071fc/m4/result.md | partial. Missing: AC-16 M6: Person, Date, Service version, Evidence file, Result pass |
| REQ-08a | AC-08<br>AC-16 | app/api/report_routes.py<br>app/dispositions.py<br>app/reports.py<br>tools/demo_phase5.py | tests/part2/test_disposition_api.py<br>tests/platform5/test_ac16_in_process.py | M6 | none | partial. Missing: AC-16 M6: Person, Date, Service version, Evidence file, Result pass |
| REQ-08b | AC-09<br>AC-16 | app/api/disposition_routes.py<br>app/dispositions.py<br>app/reports.py<br>tools/demo_phase5.py | tests/part2/test_disposition_api.py<br>tests/part2/test_disposition_integration.py<br>tests/platform5/test_ac16_in_process.py | M2<br>M6 | none | partial. Missing: AC-09 M2: Person, Date, Service version, Evidence file, Result pass; AC-09 M2 panels: Person, Date, Service version, Evidence file, Result pass; AC-16 M6: Person, Date, Service version, Evidence file, Result pass |
| REQ-09 | AC-10<br>AC-16 | app/dispositions.py<br>app/reports.py<br>tools/demo_phase5.py | tests/part2/test_disposition_api.py<br>tests/part2/test_disposition_schema.py<br>tests/platform5/test_ac16_in_process.py | M6 | none | partial. Missing: AC-16 M6: Person, Date, Service version, Evidence file, Result pass |
| REQ-10 | AC-11<br>AC-16 | app/deadlines.py<br>app/dispositions.py<br>app/reports.py<br>tools/demo_phase5.py | tests/part2/test_deadlines.py<br>tests/part2/test_disposition_api.py<br>tests/platform5/test_ac16_in_process.py | M6 | none | partial. Missing: AC-16 M6: Person, Date, Service version, Evidence file, Result pass |
| REQ-11 | AC-12 | app/escalations.py | tests/part3/test_escalations.py<br>tests/part3/test_escalations_integration.py | none | none | complete on automated evidence |
| REQ-12 | AC-13<br>AC-16 | app/api/report_routes.py<br>app/dispositions.py<br>app/report_render.py<br>app/report_template.py<br>app/reports.py<br>docs/contract/phase5/report.schema.json<br>docs/evidence/article_check.md<br>tools/demo_phase5.py | tests/platform5/test_ac16_in_process.py<br>tests/reports/test_report_schema.py<br>tests/reports/test_report_storage.py | M3<br>M6<br>ARTICLES | none | partial. Missing: AC-13 M3: Person, Date, Service version, Evidence file, Result pass; AC-16 M6: Person, Date, Service version, Evidence file, Result pass; ARTICLES: Person, Date, Service version, Evidence file, Result pass |
| REQ-13 | AC-14 | app/api/disposition_routes.py<br>app/api/report_routes.py<br>app/auth.py | tests/part2/test_disposition_api.py<br>tests/reports/test_report_api.py<br>tests/reports/test_submission.py | none | none | complete on automated evidence |
| REQ-14 | AC-15 | app/api/report_routes.py<br>app/audit.py<br>app/ledger/service.py<br>scripts/deploy-fly.sh | tests/api/test_audit.py<br>tests/part1/test_review_start.py<br>tests/part2/test_disposition_api.py | DEPLOY | none | partial. Known limitation: event lists and the ledger export are not logged as views; that is our position Q-4, which the other team has not agreed. Missing: DEPLOY: Person, Date, Service version, Evidence file, Result pass |
| REQ-15 | AC-17 | app/deadlines.py<br>app/review.py | tests/part1/test_review_detail.py<br>tests/part1/test_review_integration.py | none | none | partial. Known limitation: the indicator before classification is shown only by the console, its test checks source strings, and no one has observed it as a reviewer sees it (LIM-30) |
| REQ-16 | AC-18 | app/api/erasure_routes.py<br>app/personal_data.py<br>app/retention.py<br>docs/operations.md<br>tools/check_erasure_chain.py | tests/records/test_erasure.py | M5<br>BACKUP | docs/evidence/2026-12-13-83071fc/m5/result.md | partial. Missing: BACKUP: Person, Date, Service version, Evidence file, Result pass |
