# Consistency checks of the Phase 6 final models

| | |
| --- | --- |
| Label | Phase 6 final |
| Date | 12 December 2026 |
| Checked against | main at `ff567f5` (branch `phase6-final-models`); rerun on 13 December 2026 at main `d517931` with the branch `phase6-docs-sync` |
| Purpose | Compare each Phase 6 model with the final system in a repeatable way, keep the raw output of each check, and record every mismatch found. |

## 1. Set-up

All the checks are in [check_models.py](check_models.py). Each one:

- prints one line per item it compares
- ends with `RESULT <check>: OK` or `RESULT <check>: N mismatch(es)`
- exits 1 on a mismatch

Five checks read code and files only: routes, enums, invariants, architecture and deployment. Four read a PostgreSQL 16 database migrated to head 0011:

- `schema-dump` and `schema`, through the owner connection
- `security`, through the application role
- `monitoring`, through the application role

The database was set up exactly as the CI workflow's `test` job does it:

```
psql -h localhost -U postgres -d postgres -v ON_ERROR_STOP=1 -f tests/sql/bootstrap_roles.sql
export DATABASE_URL=...        # the value from .github/workflows/ci.yml, job test, env
export DATABASE_ADMIN_URL=...  # the same
export ENVIRONMENT=test
pip install -e '.[dev]'
alembic upgrade head
```

The connection values are set in the shell only and are never written to a file or printed by the checks. The project's Python 3.12 environment is used, with nothing added.

## 2. Commands and outputs

Run from the repository root, in the shell set up as above. `-W ignore` keeps FastAPI's warning about two duplicate operation ids out of the files.

| Check | Command | Output |
| --- | --- | --- |
| Routes vs the running app | `python -W ignore docs/models/consistency/check_models.py routes > docs/models/consistency/routes.txt` | [routes.txt](routes.txt) |
| Schema and grants at head 0011 (dump) | `python -W ignore docs/models/consistency/check_models.py schema-dump > docs/models/consistency/schema_at_head.txt` | [schema_at_head.txt](schema_at_head.txt) |
| Schema and grants vs the data model | `python -W ignore docs/models/consistency/check_models.py schema > docs/models/consistency/schema.txt` | [schema.txt](schema.txt) |
| State, tier and other enumerations | `python -W ignore docs/models/consistency/check_models.py enums > docs/models/consistency/enums.txt` | [enums.txt](enums.txt) |
| Every invariant row vs a named test | `python -W ignore docs/models/consistency/check_models.py invariants > docs/models/consistency/invariants.txt` | [invariants.txt](invariants.txt) |
| Architecture vs the imports | `python -W ignore docs/models/consistency/check_models.py architecture > docs/models/consistency/architecture.txt` | [architecture.txt](architecture.txt); first run on the draft: [architecture_first_run.txt](architecture_first_run.txt) |
| Deployment vs `fly.toml`, the Dockerfile, the workflows and the scripts | `python -W ignore docs/models/consistency/check_models.py deployment > docs/models/consistency/deployment.txt` | [deployment.txt](deployment.txt) |
| Security vs the role matrix test, `tools/m7_grants.sql` and the code | `python -W ignore docs/models/consistency/check_models.py security > docs/models/consistency/security.txt` | [security.txt](security.txt) |
| Monitoring vs `/healthz`, the dashboard, the alerts and the counters | `python -W ignore docs/models/consistency/check_models.py monitoring > docs/models/consistency/monitoring.txt` | [monitoring.txt](monitoring.txt) |

What each check compares:

- **routes**:
  - every path and method of the app's OpenAPI document, plus the `/ui/` mount, against the interface model's route table
  - the roles of every route in `tests/acceptance/test_ac14_role_matrix.py`
  - the routes `tests/platform5/test_route_inventory.py` exempts from a key
  - every `error_code` literal under `app/` against the interface model's list
- **schema**:
  - every table's columns, keys, constraints, indexes and triggers in the catalog
  - the application role's grants

  Both are compared with the data model's table.
- **enums**:
  - the event states, event types, tiers and tier days, harm field statuses, escalation and delivery statuses, notification types, retry delays, report statuses and kinds, verification triggers, head-check results, ledger entry types and projected entry types, against the behaviour model
  - the worked deadline example of contract example 2, recomputed with `app/deadlines.py` and `app/escalations.py`
- **invariants**: each of INV-1 to INV-16 names a test that exists under `tests/`, and so does every `test_*` named in any Phase 6 model.
- **architecture**: every module under `app/` is mapped to a component, and each module's imports are compared with the dependency table.
- **deployment**: each quoted text in the deployment model's "Facts checked" table is found, with whitespace squashed, in the file it names.
- **security**:
  - the authorisation matrix against the role matrix test
  - `tools/m7_grants.sql`, run as the application role (its output is in the file), against the grants table
  - the insert-only tables against the blocking triggers
  - all fourteen test and harness routes called with `ENVIRONMENT=production` in-process, each expected to answer 404
  - the quoted facts
- **monitoring**: the `/healthz` body and the dashboard built in-process, the alert codes and severities in `app/ops.py`, and the counters in `app/observability.py`.

Last run: 13 December 2026, at main `d517931` with the branch `phase6-docs-sync`, on a fresh database at head 0011. All nine checks end with `OK`.

## 3. Mismatches found

### 3.1 The model was wrong: fixed in the model

| # | Where | Found by | Mismatch | Fix |
| --- | --- | --- | --- | --- |
| 1 | Architecture model, dependency table (first draft) | architecture check ([architecture_first_run.txt](architecture_first_run.txt)) | Five edges missing (API to Harness, API to Operations, Ledger to Auth, Operations to Escalations, Operations to Worker) and one wrong (Operations to Ledger) | The table and `phase6_architecture.mmd` now follow the imports |
| 2 | Architecture diagram | reading `app/clock.py` against the module map | `app/clock.py` was drawn inside Platform; it is shared code | Removed from the Platform box |
| 3 | Behaviour model, transition T1 | reading `app/notifications.py` | It said one NOTIFICATION_REQUESTED per webhook; the code appends one per notification | Corrected in the table and the outbox text |
| 4 | Data model, `record_key` row | reading `app/personal_data.py` | It named the wrong writer; the key is created by the first seal of a value of the event, by a disposition or a report | Corrected |
| 5 | Interface model, contract status table | review | It copied a row about a sign-off outside the two teams; that row affects no route | Row left out, with a note |
| 6 | Security model, a quoted fact | security check | The quote crossed a comment line break in `tools/m7_grants.sql` | Shortened to text on one line |
| 7 | Deployment diagram | review of `app/platform.py` | The API's database edge said "application role" only; the API also uses the owner role for test reset and the clock offset | Edge label corrected |
| 7a | Behaviour model, section 3 | review on 13 December 2026 | It pointed to "section 7 of the deployment model", which has no section 7 | Now points to section 5, "Deployed version" |
| 7b | Index, interface and deployment models | pull requests 25 and 26 | The contract status date (now 11 December 2026), the report schema title (now row Δ1, agreed), the new contract section 5 and `docs/phase6/contract_audit_decisions.md`, and the claim that main differs from `83071fc` only in documents (now also `tests/phase6/test_documents.py` and `tools/m7_grants.sql`) | Updated in `phase6_models.md`, `phase6_interface_model.md` sections 5 and 6, and `phase6_deployment_model.md` section 5 |
| 7c | Security model, sections 5, 9 and 10 | the change to `tools/m7_grants.sql` and the new LIM-31 and LIM-32 | m7 now lists 18 tables, `record_key` among them; the threat table and the gaps name LIM-31 and LIM-32 | Updated |

### 3.2 The Phase 5 models differ from the final system: superseded by the Phase 6 models

| # | Phase 5 file | Mismatch with the final system | Where it is right now |
| --- | --- | --- | --- |
| 8 | `phase5_models.md` section 8.4, INV-8 | "Holds" without its exceptions. Since Rule 7 (row A8), every report read appends EVENT_VIEWED, and lists and the export append nothing (Q-4, assumed) | `phase6_invariants_and_examples.md`, INV-8 |
| 9 | `phase5_models.md` section 8.6 | Model 5 Ex-1 and Ex-2 omit the EVENT_VIEWED that each report read now appends (`tests/fixtures/phase5/model5_examples.json`, version 2) | `phase6_invariants_and_examples.md` section 2 |
| 10 | `deployment-phase5.mmd` | No Pod interface routes, no `/system/v1` prefix, no rollback after 0011, and the anchor branch described as created at deploy time; no reset-aware Chain head | `phase6_deployment.mmd`, `phase6_deployment_model.md` |
| 11 | `model2-data-schema-phase5.mmd` | Shows only the Phase 5 tables; no migration 0011 | `phase6_data_schema.mmd`, `phase6_data_model.md` |
| 12 | `model3-timeline-phase4.png` | A raster image with no source; it shows no alerts A6 and A7 and no Q-5 assumption | Text source `model3-timeline-phase4-source.mmd`; Q-5 timeline `phase6_deadline_timeline.mmd` |
| 13 | `phase4_models.md`, `phase5_models.md` | No security, monitoring, architecture or interface model | The new Phase 6 models |

### 3.3 The system differs from the contract or the requirements: kept, not fixed by a model

Since 12 December 2026, section 5 of the contract states the as-built behaviour for the other
team. "Stated" below means documented there, not agreed.

| # | Difference | Status | Recorded in |
| --- | --- | --- | --- |
| 14 | `GET /v1/events` also answers 400 for a malformed query; `POST /v1/webhooks` also answers 400; a duplicate metric sample is 200 | Stated in contract sections 5.12, 5.9 and 5.8; not agreed | `phase6_interface_model.md` section 6 |
| 15 | Report reads append EVENT_VIEWED (Rule 7) | Row A8, proposed by us, not agreed; kept at the team's decision on 10 December 2026; repeated in contract section 5.4 | interface model sections 5 and 6 |
| 16 | `GET /v1/meta`, `GET /v1/me`, `GET /v1/test/clock` and the `/system/v1` prefix | Stated in contract section 5.14 as row A9, not agreed; `/v1/meta` reports phases `[3, 4, 5]` (decision CA-3) | interface model section 5 |
| 17 | The deadline counts from the first disposition, not from awareness as in Article 73(2) | Q-5, assumed by us, not agreed; repeated in contract section 5.6 | behaviour model section 2 |
| 18 | Lists and the export append no view entry | Q-4, assumed by us, not agreed; repeated in contract section 5.4 | INV-8 |
| 19 | The application role can UPDATE 13 tables, and `detected_at`, `retain_until`, the harm field confirmations and the sample values can change undetected | LIM-26, which now names the 13 tables; `tools/m7_grants.sql` now lists all 13 | security model section 10 |
| 20 | The projection check does not compare earlier disposition rows, `reviewer_id` or the harm field confirmations | LIM-27 | security model section 7 |
| 21 | In test mode, the harness `target_url` and webhook URLs may be any address, and the harness has no key | LIM-31 | security model sections 8 and 10 |
| 22 | The API process holds the owner credential | LIM-32 | security model section 8 |
| 23 | The docstring of `app/webhooks.py` says every webhook URL appears in the export; the export carries only `url_sha256` (row Δ8) | A stale code comment; code under `app` is not changed here | this list |
| 24 | A wrong method on a known path is 404, never 405 | Stated in contract section 5.3, proposed, not agreed (decision CA-2) | interface model section 6 |
| 25 | `pod_spec.txt` names a "signed chain report"; none is produced | Stated deviation, contract section 5.15 (decision CA-9) | interface model section 6 |
