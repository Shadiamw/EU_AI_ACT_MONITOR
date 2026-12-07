# Traceability matrix

Complete, performed by an AI agent means an AI agent did the manual check. Whether that satisfies the criterion's wording on manual checks awaits the instructor's ruling.

Built by `tools/build_traceability.py` from the tests named in
`tools/check_acceptance.py`, the results table of `docs/manual_checks_phase5.md` and the
tables in the tool. Do not edit it by hand: a CI test fails when this file differs from a
fresh build. Whoever records a result rebuilds it in the same commit.

Statuses: complete on automated evidence; complete, performed by a person; complete,
performed by an AI agent; partial. A manual half counts only with a Person, a date, a
service version, an evidence file and the result pass in the results table.

**The REQ-to-AC map is UNVERIFIED in part.** `Project Requirements.docx` was not supplied
to the agent that wrote this tool. Each pair below names its source; pairs marked
inferred follow the names of the tests and routes and must be compared with that
document by a person.

## Acceptance criteria

| AC | REQ (source of the pair) | Code files | Test files | Manual check | Evidence file | Status |
| --- | --- | --- | --- | --- | --- | --- |
| AC-01 | REQ-01 (Final Cycle spec section 8) | app/ingestion.py<br>app/api/ingestion_routes.py<br>tools/emit_metrics.py | tests/part1/test_ingestion.py | none (automated) | none | complete on automated evidence |
| AC-02 | REQ-02 (Phase 5 spec 0.2) | app/gaps.py<br>app/worker.py<br>app/notifications.py | tests/worker/test_gaps.py<br>tests/worker/test_worker_system.py | M1 | none | partial. Missing: M1: Person, Date, Service version, Evidence file, Result pass |
| AC-03 | REQ-03 (inferred, UNVERIFIED) | app/ingestion.py<br>app/api/ingestion_routes.py | tests/part1/test_ingestion.py | none (automated) | none | complete on automated evidence |
| AC-04 | REQ-04 (README 8.2) | app/notifications.py<br>app/webhooks.py<br>app/api/webhook_routes.py | tests/worker/test_notifications.py | none (automated) | none | complete on automated evidence |
| AC-05 | REQ-05 (Phase 5 spec 0.2) | app/retention.py | tests/records/test_erasure.py<br>tests/records/test_retention.py | none (automated) | none | complete on automated evidence |
| AC-06 | REQ-06 (Phase 5 spec 0.2) | app/ledger/canonical.py<br>app/ledger/service.py<br>app/ledger/verify.py<br>app/ledger_ops.py<br>tools/verify_ledger.py<br>tools/chain_head.py<br>tools/m7_grants.sql | tests/api/test_export_verify.py<br>tests/ledger_ops/test_nightly.py<br>tests/reports/test_report_storage.py<br>tests/test_schema_permissions.py<br>tests/test_verify.py | M7 | none | partial. Missing: M7: Person, Date, Service version, Evidence file, Result pass |
| AC-07 | REQ-07 (Phase 5 spec 0.2) | app/review.py<br>app/evidence.py | tests/part1/test_review_decisions.py<br>tests/part1/test_review_integration.py<br>tests/part1/test_review_prefill.py | M4 | none | partial. Missing: M4: Person, Date, Service version, Evidence file, Result pass |
| AC-08 | REQ-08a (inferred, UNVERIFIED) | app/api/report_routes.py<br>app/reports.py | tests/part2/test_disposition_api.py | none (automated) | none | complete on automated evidence |
| AC-09 | REQ-08b (Phase 5 spec 0.2) | app/dispositions.py<br>app/api/disposition_routes.py | tests/part2/test_disposition_api.py<br>tests/part2/test_disposition_integration.py | M2 | none | partial. Missing: M2: Person, Date, Service version, Evidence file, Result pass |
| AC-10 | REQ-09 (inferred, UNVERIFIED) | app/dispositions.py | tests/part2/test_disposition_api.py<br>tests/part2/test_disposition_schema.py | none (automated) | none | complete on automated evidence |
| AC-11 | REQ-10 (inferred, UNVERIFIED) | app/deadlines.py<br>app/dispositions.py | tests/part2/test_deadlines.py<br>tests/part2/test_disposition_api.py | none (automated) | none | complete on automated evidence |
| AC-12 | REQ-11 (README 8.2) | app/escalations.py | tests/part3/test_escalations.py<br>tests/part3/test_escalations_integration.py | none (automated) | none | complete on automated evidence |
| AC-13 | REQ-12 (Phase 5 spec 0.2) | app/reports.py<br>app/report_template.py<br>app/report_render.py<br>app/api/report_routes.py<br>docs/contract/phase5/report.schema.json | tests/reports/test_report_schema.py<br>tests/reports/test_report_storage.py | M3 | none | partial. Missing: M3: Person, Date, Service version, Evidence file, Result pass |
| AC-14 | REQ-13 (Phase 5 spec 0.2) | app/auth.py<br>app/api/disposition_routes.py<br>app/api/report_routes.py | tests/part2/test_disposition_api.py<br>tests/reports/test_report_api.py<br>tests/reports/test_submission.py | none (automated) | none | complete on automated evidence |
| AC-15 | REQ-14 (Final Cycle spec section 8) | app/audit.py<br>app/ledger/service.py | tests/api/test_audit.py<br>tests/part1/test_review_start.py<br>tests/part2/test_disposition_api.py | none (automated) | none | complete on automated evidence |
| AC-16 | REQ-12 (Final Cycle spec section 8) | tools/demo_phase5.py<br>app/reports.py<br>app/dispositions.py | tests/platform5/test_ac16_in_process.py | M6 | none | partial. Missing: M6: Person, Date, Service version, Evidence file, Result pass |
| AC-17 | REQ-15 (inferred, UNVERIFIED) | app/deadlines.py<br>app/review.py | tests/part1/test_review_detail.py<br>tests/part1/test_review_integration.py | none (automated) | none | complete on automated evidence |
| AC-18 | REQ-16 (Phase 5 spec 0.2) | app/retention.py<br>app/personal_data.py<br>app/api/erasure_routes.py<br>tools/check_erasure_chain.py | tests/records/test_erasure.py | M5 | none | partial. Missing: M5: Person, Date, Service version, Evidence file, Result pass |

## Requirements

| REQ | Criteria | Code files | Test files | Manual checks | Evidence file | Status |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-01 | AC-01 | app/api/ingestion_routes.py<br>app/ingestion.py<br>tools/emit_metrics.py | tests/part1/test_ingestion.py | none | none | complete on automated evidence |
| REQ-02 | AC-02 | app/gaps.py<br>app/notifications.py<br>app/worker.py | tests/worker/test_gaps.py<br>tests/worker/test_worker_system.py | M1 | none | partial. Missing: AC-02 M1: Person, Date, Service version, Evidence file, Result pass |
| REQ-03 | AC-03 | app/api/ingestion_routes.py<br>app/ingestion.py | tests/part1/test_ingestion.py | none | none | complete on automated evidence |
| REQ-04 | AC-04 | app/api/webhook_routes.py<br>app/notifications.py<br>app/webhooks.py | tests/worker/test_notifications.py | none | none | complete on automated evidence |
| REQ-05 | AC-05 | app/retention.py | tests/records/test_erasure.py<br>tests/records/test_retention.py | none | none | complete on automated evidence |
| REQ-06 | AC-06 | .github/workflows/chain-head.yml<br>app/ledger/canonical.py<br>app/ledger/service.py<br>app/ledger/verify.py<br>app/ledger_ops.py<br>tools/chain_head.py<br>tools/m7_grants.sql<br>tools/verify_ledger.py | tests/api/test_export_verify.py<br>tests/ledger_ops/test_nightly.py<br>tests/reports/test_report_storage.py<br>tests/test_schema_permissions.py<br>tests/test_verify.py | M7<br>ANCHOR | none | partial. Missing: AC-06 M7: Person, Date, Service version, Evidence file, Result pass; ANCHOR: Person, Date, Service version, Evidence file, Result pass |
| REQ-07 | AC-07 | app/evidence.py<br>app/review.py | tests/part1/test_review_decisions.py<br>tests/part1/test_review_integration.py<br>tests/part1/test_review_prefill.py | M4 | none | partial. Missing: AC-07 M4: Person, Date, Service version, Evidence file, Result pass |
| REQ-08a | AC-08 | app/api/report_routes.py<br>app/reports.py | tests/part2/test_disposition_api.py | none | none | complete on automated evidence |
| REQ-08b | AC-09 | app/api/disposition_routes.py<br>app/dispositions.py | tests/part2/test_disposition_api.py<br>tests/part2/test_disposition_integration.py | M2 | none | partial. Missing: AC-09 M2: Person, Date, Service version, Evidence file, Result pass |
| REQ-09 | AC-10 | app/dispositions.py | tests/part2/test_disposition_api.py<br>tests/part2/test_disposition_schema.py | none | none | complete on automated evidence |
| REQ-10 | AC-11 | app/deadlines.py<br>app/dispositions.py | tests/part2/test_deadlines.py<br>tests/part2/test_disposition_api.py | none | none | complete on automated evidence |
| REQ-11 | AC-12 | app/escalations.py | tests/part3/test_escalations.py<br>tests/part3/test_escalations_integration.py | none | none | complete on automated evidence |
| REQ-12 | AC-13<br>AC-16 | app/api/report_routes.py<br>app/dispositions.py<br>app/report_render.py<br>app/report_template.py<br>app/reports.py<br>docs/contract/phase5/report.schema.json<br>docs/evidence/article_check.md<br>tools/demo_phase5.py | tests/platform5/test_ac16_in_process.py<br>tests/reports/test_report_schema.py<br>tests/reports/test_report_storage.py | M3<br>M6<br>ARTICLES | none | partial. Missing: AC-13 M3: Person, Date, Service version, Evidence file, Result pass; AC-16 M6: Person, Date, Service version, Evidence file, Result pass; ARTICLES: Person, Date, Service version, Evidence file, Result pass |
| REQ-13 | AC-14 | app/api/disposition_routes.py<br>app/api/report_routes.py<br>app/auth.py | tests/part2/test_disposition_api.py<br>tests/reports/test_report_api.py<br>tests/reports/test_submission.py | none | none | complete on automated evidence |
| REQ-14 | AC-15 | app/audit.py<br>app/ledger/service.py<br>scripts/deploy-fly.sh | tests/api/test_audit.py<br>tests/part1/test_review_start.py<br>tests/part2/test_disposition_api.py | DEPLOY | none | partial. Missing: DEPLOY: Person, Date, Service version, Evidence file, Result pass |
| REQ-15 | AC-17 | app/deadlines.py<br>app/review.py | tests/part1/test_review_detail.py<br>tests/part1/test_review_integration.py | none | none | complete on automated evidence |
| REQ-16 | AC-18 | app/api/erasure_routes.py<br>app/personal_data.py<br>app/retention.py<br>docs/operations.md<br>tools/check_erasure_chain.py | tests/records/test_erasure.py | M5<br>BACKUP | none | partial. Missing: AC-18 M5: Person, Date, Service version, Evidence file, Result pass; BACKUP: Person, Date, Service version, Evidence file, Result pass |
