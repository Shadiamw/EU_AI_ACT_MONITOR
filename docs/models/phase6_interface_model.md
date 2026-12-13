# Interface model

| | |
| --- | --- |
| Title | Interface model: every route, its roles and its answers |
| Label | Phase 6 final |
| Date | 12 December 2026 |
| Checked against | main at `ff567f5`; checks rerun at `d517931` on 13 December 2026 |
| Purpose | One table of every route the service answers, with its method, path, the roles that may call it and its status codes, derived from the code (`app/main.py`, `app/api/*_routes.py`, `app/auth.py`, `app/errors.py`) and from the role matrix test (`tests/acceptance/test_ac14_role_matrix.py`); the `/system` prefix, the harness routes and the error shapes; and the shared contract's status table. |

The route table below is compared with the running application by
`python docs/models/consistency/check_models.py routes` (output in
[consistency/routes.txt](consistency/routes.txt)): the set of methods and paths must be equal, the
roles of every route in the role matrix must equal the matrix's allowed roles, every status the
matrix expects for an allowed caller must be listed here, and every error code named here must
exist in the code. The status codes beyond those the matrix exercises were read from the code;
the check does not prove that each is reachable.

## 1. How a caller is identified

- **Key.** `Authorization: Bearer <key>` (scheme case-insensitive, one token, at most 4,096
  characters). The key's SHA-256 hex digest is compared with `hmac.compare_digest` against every
  digest in `api_key`; no early exit (`app/auth.py`). Only digests are stored.
- **Roles.** `SYSTEM` (bound to one `system_id`, e.g. `sys-42`), `REVIEWER` (`rev-1`; `rev-2`
  only when `REVIEWER_2_KEY` is set) and `VIEWER` (`viewer-1`). The keys are seeded from
  `INGEST_KEY_SYS_42`, `REVIEWER_KEY`, `VIEWER_KEY` and `REVIEWER_2_KEY`.
- **Order of checks** (`auth.require`): no valid key gives 401 `MISSING_OR_INVALID_KEY`, then a
  role outside the route's list gives 403 `FORBIDDEN_ROLE`; bodies are read and resources looked
  up only after that.
- **Test-mode routes** (`/v1/test/*`): `ENVIRONMENT` other than `test` gives the standard 404
  before any key check; in test mode the seeded `REVIEWER_KEY` and `VIEWER_KEY` are also accepted
  when `api_key` is empty (`_principal_from_seed_keys`, so a reset can bootstrap).
- **Harness routes** (`/system/test*`, `/tester/test*`): no key; 404 outside test mode.

## 2. Route table

Roles: the roles that get the route's own answer; every other role gets 403 `FORBIDDEN_ROLE`
and a missing or unknown key 401 `MISSING_OR_INVALID_KEY`. "no key" means no key is checked.
Answers list success codes first, then errors with their `error_code`.

| Method and path | Roles | Answers | Code |
| --- | --- | --- | --- |
| `POST /v1/metrics` | SYSTEM | 201 stored sample (`sample_id`, plus `flagged_event_id` on a breach); 200 duplicate; 400 MALFORMED_BODY; 401; 403 FORBIDDEN_ROLE; 403 SYSTEM_MISMATCH | `ingestion_routes.py`, `ingestion.py` |
| `GET /v1/events` | SYSTEM, REVIEWER, VIEWER | 200 bare array of summaries (`limit` default 50, at most 200; `offset`); 400 MALFORMED_BODY for a bad query value; 401 | `ingestion_routes.py` |
| `GET /v1/events/{event_id}` | REVIEWER, VIEWER | 200 Event object; appends EVENT_VIEWED, and REVIEW_STARTED on a reviewer's first view of a FLAGGED breach event; 401; 403; 404 NOT_FOUND | `ingestion_routes.py` |
| `POST /v1/events/{event_id}/disposition` | REVIEWER | 200 updated Event; 400 MALFORMED_BODY, RATIONALE_REQUIRED; 401; 403; 404; 409 ALREADY_ERASED, EVENT_NOT_REVIEWABLE, HARM_FIELDS_UNCONFIRMED, DEADLINE_EXTENSION_REQUIRES_RATIONALE | `disposition_routes.py`, `dispositions.py`, `review.py` |
| `GET /v1/events/{event_id}/report` | REVIEWER | 200 report JSON or PDF (`format=json\|pdf`) with `ETag`, `X-Report-Id`, `X-Report-Version`, `X-Report-Sha256`; appends EVENT_VIEWED (Rule 7) and, on the first read, REPORT_ASSEMBLED; 400 MALFORMED_QUERY; 401; 403; 404; 409 NO_DISPOSITION; 410 RECORD_ERASED | `report_routes.py`, `reports.py` |
| `POST /v1/events/{event_id}/report/submission` | REVIEWER | 201 submission record; 400 MALFORMED_BODY; 401; 403; 404; 409 NOT_SUBMITTABLE, REPORT_NOT_CURRENT, REPORT_HASH_MISMATCH, REPORT_ALREADY_SUBMITTED; 410 RECORD_ERASED | `report_routes.py`, `reports.py` |
| `GET /v1/events/{event_id}/reports` | REVIEWER, VIEWER | 200 bare array of report versions with `status`; appends nothing; 401; 403; 404 | `report_routes.py` |
| `GET /v1/reports/{report_id}` | REVIEWER | 200 one stored report version; appends EVENT_VIEWED (Rule 7); 400 MALFORMED_QUERY; 401; 403; 404; 410 RECORD_ERASED | `report_routes.py` |
| `POST /v1/events/{event_id}/erasure` | REVIEWER | 200 `{event_id, erased_at, erased_fields}`; 400 MALFORMED_BODY; 401; 403; 404; 409 RETENTION_NOT_EXPIRED, ALREADY_ERASED | `erasure_routes.py`, `retention.py` |
| `GET /v1/events/{event_id}/audit` | REVIEWER, VIEWER | 200 array of `{actor_id, action, timestamp}`, built before its own AUDIT_VIEWED is appended; 401; 403; 404 | `ledger_routes.py` |
| `GET /v1/ledger/export` | REVIEWER, VIEWER | 200 every entry with its eight fields; appends nothing; 401; 403 | `ledger_routes.py` |
| `GET /v1/ledger/verify` | REVIEWER, VIEWER | 200 `{valid, entries_checked, first_mismatch}`; 401; 403 | `ledger_routes.py` |
| `POST /v1/ledger/verifications` | REVIEWER | 201 the MANUAL run; 401; 403; 500 INTERNAL_ERROR after a lock wait longer than `LOCK_TIMEOUT` | `ops_routes.py` |
| `GET /v1/ledger/verifications` | REVIEWER, VIEWER | 200 bare array of runs, newest first (`limit` 1 to 100, default 10); 400 MALFORMED_QUERY; 401; 403 | `ops_routes.py` |
| `GET /v1/ops/dashboard` | REVIEWER, VIEWER | 200 dashboard (see the monitoring model); 401; 403 | `ops_routes.py`, `ops.py` |
| `POST /v1/webhooks` | REVIEWER, VIEWER | 201 `{webhook_id}` after a 2xx verification ping; 400 MALFORMED_BODY; 401; 403; 422 WEBHOOK_UNVERIFIED | `webhook_routes.py`, `webhooks.py` |
| `GET /v1/meta` | no key | 200 `{interface_version: "1.0.0-draft", phases: [3, 4, 5], test_routes, build}` | `discovery_routes.py` |
| `GET /v1/me` | SYSTEM, REVIEWER, VIEWER | 200 `{actor_id, role, system_id}` of the presented key; 401 | `discovery_routes.py` |
| `GET /v1/test/clock` | REVIEWER, VIEWER (test mode) | 200 `{simulated_time, offset_seconds}`; 401; 403; 404 outside test mode | `test_routes.py` |
| `POST /v1/test/clock/advance` | REVIEWER, VIEWER (test mode) | 200 `{simulated_time}`; 400 MALFORMED_BODY (negative, not an integer, or to or past 9999-07-01); 401; 403; 404 outside test mode | `test_routes.py`, `platform.py` |
| `POST /v1/test/reset` | REVIEWER, VIEWER (test mode) | 204; 401; 403; 404 outside test mode; 500 INTERNAL_ERROR after three aborted truncate attempts | `test_routes.py`, `platform.py` |
| `GET /v1/test/suite` | REVIEWER (test mode) | 200 `{run}`; 401; 403; 404 outside test mode | `test_routes.py` |
| `POST /v1/test/suite` | REVIEWER (test mode) | 202 run accepted; 200 a run is already in progress; 400 MALFORMED_BODY; 401; 403; 404 outside test mode | `test_routes.py` |
| `GET /healthz` | no key | 200 eight fields (see the monitoring model); 503 when the database is unreachable or the sweeper is stale | `health_routes.py` |
| `GET /livez` | no key | 200 `{ok: true}` | `health_routes.py` |
| `GET /pod_spec.txt` | no key | 200 the text of `pod_spec.txt`; 404 when the file is missing from the image | `main.py` |
| `GET /` | no key | 307 to `/ui/` | `main.py` |
| `GET /ui/` | no key | static console files (`app/static`, mounted with `html=True`) | `main.py` |
| `GET /system/test` | no key (test mode) | 200 `{service, ready, endpoints}`; 404 outside test mode | `harness_routes.py` |
| `POST /system/test` | no key (test mode) | as `GET /system/test` | `harness_routes.py` |
| `POST /system/test/setup` | no key (test mode) | 201 `{session_id}` after a full reset; 400; 409 session exists or another session is active; 500 | `harness_routes.py`, `harness.py` |
| `GET /system/test/report` | no key (test mode) | 200 `{session_id, coverage: {code: null}}`; 400; 404; 409 preparation in progress | `harness_routes.py`, `harness.py` |
| `GET /tester/test` | no key (test mode) | 200 `{service, ready, endpoints}` | `harness_routes.py` |
| `POST /tester/test` | no key (test mode) | as `GET /tester/test` | `harness_routes.py` |
| `POST /tester/test/setup` | no key (test mode) | 201 `{session_id}` after the target's setup; 400; the target's error passed on; 500 | `harness_routes.py`, `harness.py` |
| `POST /tester/test/run` | no key (test mode) | 200 the report; 400; 404; 409 running or finished; 500 with source `tester` on abort | `harness_routes.py`, `harness.py` |
| `GET /tester/test/report` | no key (test mode) | 200 `{session_id, target_url, results, coverage}`; 400; 404; 409 before the run ends | `harness_routes.py`, `harness.py` |

Any other path, and a wrong method on a known path, is 404 `NOT_FOUND` (there is no 405).
FastAPI's validation error becomes 400 `MALFORMED_BODY`. Any unhandled exception becomes 500
`INTERNAL_ERROR` with a fixed message; only the exception's type name is logged (`app/errors.py`).

## 3. The `/system` prefix

`_SystemPrefixMiddleware` (`app/main.py`), the outermost middleware, removes `/system` from any
path that starts with `/system/v1/`, `/system/healthz` or `/system/livez` (or equals
`/system/v1`), for every method, before routing. So `/system/v1/events` is `/v1/events` with the
same keys, roles and checks, including the write routes and the test routes; Rule 7 appends
EVENT_VIEWED for a prefixed report read too. It is a rewrite, not a mount: the route table above
and the OpenAPI schema list only unprefixed paths, and the request log records the rewritten
path. `/system/test*` is not rewritten. Test: `tests/api/test_discovery.py::test_system_prefix_routes_project_endpoints_without_touching_harness`.

## 4. Error shapes

| Where | Shape | Source |
| --- | --- | --- |
| `/v1/*`, `/healthz`, `/livez`, `/pod_spec.txt` | `{"error_code": "...", "message": "..."}`, exactly two keys | `app/errors.py` |
| `/system/test*`, `/tester/test*` | `{"message": "...", "source": "system" \| "tester" \| "communication" \| "unknown"}` | `app/api/harness_routes.py`, `app/harness.py` |
| `GET /healthz` 503 | the same eight keys as 200; with the database down, `version` from the environment and `last_verification`, `last_verification_age_seconds`, `reset_count` null | `app/api/health_routes.py` |

Error codes used by the code: `MALFORMED_BODY`, `MALFORMED_QUERY`, `RATIONALE_REQUIRED`,
`MISSING_OR_INVALID_KEY`, `FORBIDDEN_ROLE`, `SYSTEM_MISMATCH`, `NOT_FOUND`, `ALREADY_ERASED`,
`EVENT_NOT_REVIEWABLE`, `HARM_FIELDS_UNCONFIRMED`, `DEADLINE_EXTENSION_REQUIRES_RATIONALE`,
`NO_DISPOSITION`, `NOT_SUBMITTABLE`, `REPORT_NOT_CURRENT`, `REPORT_HASH_MISMATCH`,
`REPORT_ALREADY_SUBMITTED`, `RETENTION_NOT_EXPIRED`, `RECORD_ERASED`, `WEBHOOK_UNVERIFIED`,
`INTERNAL_ERROR`.

## 5. The shared contract's status table

From [docs/contract/pod_contract_phase5.md](../contract/pod_contract_phase5.md), "Status as of
11 December 2026", with where each row lives in the route table. One row of that table, on a
sign-off outside the two teams, affects no route and is left out. Section 5 of the contract,
added on 12 December 2026 ([contract_audit_decisions.md](../phase6/contract_audit_decisions.md),
CA-5), states how the system behaves as built; its statements are not agreed rows unless they
repeat an agreed row and name it.

| Item | Status | Routes it affects |
| --- | --- | --- |
| Base contract (`Contracts Schemas.docx`, `pod_spec.txt`), section 1 of the contract | Wins where section 1 and `Contracts Schemas.docx` differ; the agreed rows of section 2 amend it | Every `/v1` route of `pod_spec.txt` |
| Rows Δ1 to Δ11 | Agreed by the other team on 22 November 2026 | Report object, report, submission, report list and by id, verification runs, erasure, error codes, `WEBHOOK_REGISTERED` payload, clock bound, dashboard (internal), `--anchor` |
| Rows A1 to A7 | Agreed by the other team on 22 November 2026 | `/healthz` fields, sample bound, sealed rationale, entry types, event after erasure, reset, disposition on an erased event |
| Row A8 | Proposed by us, not agreed; no objection was received by the deadline; kept at the team's decision on 10 December 2026. Merged into main on 11 December 2026 (pull request 22); live on a deployment from its first redeploy of main after that merge | Each successful `GET /v1/events/{event_id}/report` and `GET /v1/reports/{report_id}` appends EVENT_VIEWED |
| Q-4 | Position assumed by us, not agreed by the other team | Event lists and the ledger export are not views and append nothing |
| Q-5 | Position assumed by us, not agreed by the other team | The deadline counts from the first disposition (see the behaviour models) |
| M6 | Performed by a named member of our team, not the other team | none |
| Pod interface routes | Additive, not in any agreed row, to be named in the redeploy notice; stated in section 5.14 as row A9, not agreed | `GET /v1/meta`, `GET /v1/me`, `GET /v1/test/clock`, the `/system/v1` prefix |
| Section 5, statements 5.1 to 5.15 | Stated by us as built, not agreed; 5.3 and the admin-key line of 5.2 are marked proposed | Every route: reset and setup, keys and roles, errors, ledger-appending reads, export, ingest, notifications, clock, lock wait, event list, retention, the Pod routes |

## 6. Where the system differs from the contract text

Each was checked in the code; none is a change made by this model. "Stated" means that section 5
of the contract now states the behaviour as built: the difference is documented for the other
team, but it is not agreed.

| Contract text (`pod_spec.txt`) | System | Covered by |
| --- | --- | --- |
| `GET /v1/events` errors: 401 | Also 400 `MALFORMED_BODY` for a malformed `since`, `limit`, `offset`, `state` or `type` | stated in section 5.12 and 5.5, not agreed |
| `GET /v1/events/{event_id}` errors: 404 | Also 401, and 403 for a SYSTEM key | stated in section 5.2, not agreed |
| `POST /v1/metrics` 201 | A duplicate sample is 200 with the original ids | stated in section 5.8, not agreed |
| `POST /v1/webhooks` errors: 422 | Also 400 `MALFORMED_BODY` | stated in sections 5.5 and 5.9, not agreed |
| `POST /v1/test/reset` 204 | Can be 500 | row A6 (agreed) |
| Report reads have no side effect beyond assembly | Each successful read appends EVENT_VIEWED | row A8 (proposed, not agreed), repeated in section 5.4 |
| no discovery or clock-read routes | `GET /v1/meta`, `GET /v1/me`, `GET /v1/test/clock`, `/system/v1` | stated in section 5.14 as row A9, not agreed |
| no answer named for a wrong method | 404 `NOT_FOUND`, never 405 | stated in section 5.3, proposed, not agreed |
| "signed chain report" | No signed chain report; chain heads are stored unsigned on `chain-heads` | stated deviation, section 5.15 |
