# Security model

| | |
| --- | --- |
| Title | Security: trust boundaries, actors and authentication, authorisation, data protection, tamper evidence, operational security, threats and known gaps |
| Label | Phase 6 final |
| Date | 12 December 2026 |
| Checked against | main at `ff567f5`; checks rerun at `d517931` on 13 December 2026 |
| Purpose | One place that states what protects the service, what each control detects or prevents, the evidence for it (a named test, a check output or a file), and what it leaves open. No earlier phase had a security model. Read with [phase6_interface_model.md](phase6_interface_model.md) (routes), [phase6_data_model.md](phase6_data_model.md) (grants and triggers) and `docs/assurance_case.md` (LIM entries). |

Diagram sources [phase6_security_trust_boundaries.mmd](phase6_security_trust_boundaries.mmd) and
[phase6_security_tamper_layers.mmd](phase6_security_tamper_layers.mmd); images beside them as PNG
and SVG.

![Trust boundaries](phase6_security_trust_boundaries.png)

![Tamper-evidence layers](phase6_security_tamper_layers.png)

**Check.** `python docs/models/consistency/check_models.py security` does four things
([consistency/security.txt](consistency/security.txt)):

- compares section 4 with the role matrix test `tests/acceptance/test_ac14_role_matrix.py`
- runs `tools/m7_grants.sql` as the application role on a database at head 0011, prints its output, and compares it with section 5
- calls every test-mode route in-process with `ENVIRONMENT` set to something other than `test` and expects 404
- looks up every quoted text of section 11

## 1. Trust boundaries

| Boundary | Between | What crosses it | Control |
| --- | --- | --- | --- |
| TB1 | Internet and the Fly app | HTTPS requests from the monitored system, reviewers, viewers, testers, the console and the Chain head workflow | HTTPS forced (`fly.toml`); Bearer key on every `/v1` route except `/v1/meta`; test-mode gate on the test and harness routes |
| TB2 | The app processes and PostgreSQL | SQL | Two roles: the application role (`DATABASE_URL`) for requests and the worker; the owner role (`DATABASE_ADMIN_URL`) for `prepare`, test reset and the clock offset |
| TB3 | GitHub and the Fly app | The Chain head download (viewer key) | Viewer key as an Actions secret, given to one step; export kept on the runner |
| TB4 | The Fly app and outside receivers | Webhook POSTs from the worker, and from the API process for the ping on registration and for deliveries on a test clock advance; harness calls to a tester's `target_url` (`POST /tester/test/setup`) | Webhook URL check (strict outside test mode only); no check on a harness `target_url` (section 10) |

## 2. Actors and authentication

| Actor | Credential | How it is checked |
| --- | --- | --- |
| Monitored system `sys-42` | SYSTEM key (`INGEST_KEY_SYS_42`) | The `Authorization: Bearer` key is hashed with SHA-256. The hex digest is compared with `hmac.compare_digest` against every digest in `api_key`; only digests are stored (`app/auth.py`). No key, a malformed header or an unknown key gives 401 `MISSING_OR_INVALID_KEY`. A known key with the wrong role gives 403 `FORBIDDEN_ROLE`. A SYSTEM key that posts another system's samples gives 403 `SYSTEM_MISMATCH`. |
| Reviewer `rev-1`, and `rev-2` when `REVIEWER_2_KEY` is set | REVIEWER key | as above |
| Viewer `viewer-1` | VIEWER key | as above |
| Anyone | none | `/healthz`, `/livez`, `/v1/meta`, `/pod_spec.txt`, `/`, `/ui/`; and, in test mode only, `/system/test*` and `/tester/test*` |
| Deployer | Fly account; the owner connection through the Fly secrets | Outside the application |
| Chain head workflow | `POD_VIEWER_KEY` (Actions secret) and `github.token` | Each in one step's `env` only; checkouts use `persist-credentials: false` |

There are three roles, SYSTEM, REVIEWER and VIEWER, and no per-user accounts. The keys of the
deployment are the published test keys in `fly.toml` (LIM-03). Anyone who reads the repository
holds every role.

**Test mode.** `ENVIRONMENT=test` (set in `fly.toml`) turns on four things:

- `/v1/test/*`
- the harness under `/system/test*` and `/tester/test*`
- the seed
- a webhook URL check that accepts any address

With any other value, every test and harness route answers 404 before any key check. The check's local run confirms this ([consistency/security.txt](consistency/security.txt)). Two tests cover it:

- `test_test_clock_is_404_outside_test`
- `test_suite_is_404_outside_test_and_403_for_a_viewer`

No test in `tests/` pins the 404 for the harness routes outside test mode; only the check's run does.

## 3. The `/system` prefix

`_SystemPrefixMiddleware` (`app/main.py`) is the outermost middleware. It strips `/system` from:

- every path under `/system/v1/`
- `/system/v1`
- `/system/healthz`
- `/system/livez`

So every `/v1` route is also reachable under `/system/v1`. The stripped request then goes through the same key check and role check, so the prefix adds no access. `/system/test*` is not rewritten. Test: `test_system_prefix_routes_project_endpoints_without_touching_harness`.

## 4. Authorisation matrix

Roles allowed by the code. Every other role gets 403 and no key gets 401. The rows with a role are
compared with the role matrix test, which calls each route with each role.

| Method and path | Roles |
| --- | --- |
| `POST /v1/metrics` | SYSTEM |
| `GET /v1/events` | SYSTEM, REVIEWER, VIEWER |
| `GET /v1/events/{event_id}` | REVIEWER, VIEWER |
| `POST /v1/events/{event_id}/disposition` | REVIEWER |
| `GET /v1/events/{event_id}/report` | REVIEWER |
| `POST /v1/events/{event_id}/report/submission` | REVIEWER |
| `GET /v1/events/{event_id}/reports` | REVIEWER, VIEWER |
| `GET /v1/reports/{report_id}` | REVIEWER |
| `POST /v1/events/{event_id}/erasure` | REVIEWER |
| `GET /v1/events/{event_id}/audit` | REVIEWER, VIEWER |
| `GET /v1/ledger/export` | REVIEWER, VIEWER |
| `GET /v1/ledger/verify` | REVIEWER, VIEWER |
| `GET /v1/ledger/verifications` | REVIEWER, VIEWER |
| `POST /v1/ledger/verifications` | REVIEWER |
| `GET /v1/ops/dashboard` | REVIEWER, VIEWER |
| `POST /v1/webhooks` | REVIEWER, VIEWER |
| `GET /v1/me` | SYSTEM, REVIEWER, VIEWER |
| `GET /v1/test/clock` | REVIEWER, VIEWER (test mode) |
| `POST /v1/test/clock/advance` | REVIEWER, VIEWER (test mode) |
| `POST /v1/test/reset` | REVIEWER, VIEWER (test mode) |
| `GET /v1/test/suite` | REVIEWER (test mode) |
| `POST /v1/test/suite` | REVIEWER (test mode) |
| `GET /v1/meta`, `GET /healthz`, `GET /livez`, `GET /pod_spec.txt`, `GET /`, `GET /ui/` | no key |
| `/system/test`, `/system/test/setup`, `/system/test/report`, `/tester/test`, `/tester/test/setup`, `/tester/test/run`, `/tester/test/report` | no key, test mode only |

Tests:

- `test_role_matrix` and `test_a_non_reviewer_is_denied_both_actions_and_the_reviewer_is_not`, in the HTTP runner
- `test_every_project_route_is_in_the_role_matrix_and_the_contract_inventory`, which fails when a route is missing from the matrix
- `test_system_principal_is_forbidden`

## 5. Grants of the application role

Output of `tools/m7_grants.sql` at head 0011, for the 18 tables it lists (the five insert-only
tables and the thirteen mutable ones; `record_key` was added to its third query by the pull
request "Phase 6: Documentation sync").

| Table | Privileges |
| --- | --- |
| `ledger_entry` | INSERT, SELECT |
| `disposition` | INSERT, SELECT |
| `report` | INSERT, SELECT |
| `report_submission` | INSERT, SELECT |
| `ledger_verification_run` | INSERT, SELECT |
| `api_key` | INSERT, SELECT, UPDATE |
| `breach_series` | INSERT, SELECT, UPDATE |
| `escalation` | INSERT, SELECT, UPDATE |
| `event` | INSERT, SELECT, UPDATE |
| `harm_field` | INSERT, SELECT, UPDATE |
| `metric_sample` | INSERT, SELECT, UPDATE |
| `monitored_system` | INSERT, SELECT, UPDATE |
| `notification` | INSERT, SELECT, UPDATE |
| `notification_delivery` | INSERT, SELECT, UPDATE |
| `record_key` | INSERT, SELECT, UPDATE |
| `sweeper_heartbeat` | INSERT, SELECT, UPDATE |
| `threshold_version` | INSERT, SELECT, UPDATE |
| `webhook` | INSERT, SELECT, UPDATE |

`tools/m7_grants.sql` does not list three tables, which the application role can only read:
`clock_state`, `harm_context` and `platform_counter` (SELECT only). The schema check compares
their grants ([phase6_data_model.md](phase6_data_model.md) section 1).

So the application role can UPDATE 13 tables. It holds DELETE and TRUNCATE on no table.
The five insert-only tables also have a statement-level trigger, `BEFORE DELETE OR UPDATE`, that
raises for every role, the owner included. The trigger does not fire on TRUNCATE. Tests:

- `test_the_application_role_holds_delete_on_no_table`
- `test_delete_as_the_application_role_is_a_permission_error`
- `test_select_insert_and_update_are_still_held`
- `test_app_role_cannot_update_delete_or_truncate`
- `test_owner_update_and_delete_fail_while_trigger_enabled`
- `test_trigger_definition_blocks_update_and_delete_but_not_truncate`

## 6. Data protection

**Sealed data.** Every personal value that goes into an append-only store is sealed under the
record key of its event with AES-256-GCM. Those values are:

- the disposition rationale
- the ledger payload that carries it
- the report bytes

Each sealed value uses a fresh 12-byte nonce. The associated data is `subject_id|field`, so a sealed value cannot be moved to another event or field (`app/personal_data.py`). Tests:

- `test_sealed_values_differ_for_the_same_text`
- `test_a_changed_sealed_value_is_refused`
- `test_report_bytes_are_sealed_at_rest`

**Record keys.** One 32-byte key per event, in `record_key`, stored unwrapped beside the data (D7, LIM-24). Sealing gives erasure, not confidentiality: anyone who can read the database can read the sealed values.

**Erasure.** `POST /v1/events/{event_id}/erasure` (REVIEWER) is refused before `retain_until` (409 `RETENTION_NOT_EXPIRED`). After it, the erasure does four things:

1. Sets the key to NULL with an UPDATE; the row stays.
2. Sets the plain evidence text of the harm fields to null.
3. Sets `event.erased_at`.
4. Appends RECORD_ERASED, with field names only.

No ledger field changes, so the chain stays valid. Erasure is permanent only once every backup that holds the key has expired, and the backup retention is unknown (Q-6, `docs/operations.md` item 7). Test: `test_nothing_is_erased_before_retain_until`.

**Webhook addresses.** The `webhook` row stores the URL in clear, and the ledger and the export carry only `url_sha256` (LIM-13). Test: `test_webhook_registered_carries_url_sha256_not_url`.

## 7. Tamper evidence

| Layer | Detects | Does not detect | Evidence |
| --- | --- | --- | --- |
| 1. Privileges and triggers | Any UPDATE or DELETE of an insert-only row, by any role; any DELETE by the application role | UPDATE of the 13 mutable tables by the application role (LIM-26); any change by the owner with the trigger disabled | section 5 tests; `test_owner_can_edit_with_trigger_disabled_and_trigger_is_restored` |
| 2. Hash chain | A changed, inserted or removed entry inside the chain: `hash` is SHA-256 over `prev_hash` and the canonical entry. Detected by `GET /v1/ledger/verify` and by `tools/verify_ledger.py` on an export (standard library only) | Truncation of the newest entries, or a rewritten tail with valid hashes (LIM-04) | `test_ac06_payload_tamper_is_detected`, `test_g_tampering_is_detected_the_same_way_by_all_three`, `test_deleted_rows_through_the_api` |
| 3. Projection check | A row that disagrees with a replay of seven entry types: the event state, deadline, system and metric values; the number of disposition rows and the latest row; the harm field statuses; the report hashes | An earlier disposition row, `reviewer_id`, harm field confirmations (LIM-27); columns not replayed, such as `detected_at` and `retain_until` (LIM-26) | `test_projection_check_finds_each_edited_column`, `test_projection_check_finds_an_edited_event_state`, `test_projection_check_finds_an_edited_report_hash` |
| 4. Nightly verification | Each night: the chain, a head shorter than or different from the last run's (REGRESSED), the projection, and stored report bytes. Results are kept in `ledger_verification_run`, and alert A1 is raised | A change made and undone between two runs; anything layers 2 and 3 miss | `test_head_regression_is_detected`, `test_tampered_report_bytes_are_found_by_the_nightly_check` |
| 5. External anchor | The head stored outside the database, on the `chain-heads` branch: truncation below the head, or a forged anchored entry. It is reset-aware: a reset with a newer entry 1 restarts the series, and an old chain with a raised counter is refused | Changes after the last anchor (up to a day); a restart is explained only by comparing `reset_count` with the booked windows | `test_anchor_detects_truncation_below_the_anchor`, `test_anchor_detects_a_forged_anchored_entry`, `test_equal_reset_count_and_a_forged_head_entry_fails_as_today`, `test_a_raised_reset_count_on_an_old_chain_is_refused`, `test_a_raised_reset_count_with_a_tampered_export_fails` |

## 8. Operational security

**Secrets and keys.**

- **Settings in `fly.toml`.** The database URLs are Fly secrets. The three keys in `fly.toml` `[env]` are published test keys, not secrets (LIM-03).
- **Fixed role passwords.** The role passwords are fixed values. They are written in `scripts/deploy-fly.sh` and `scripts/cloud-bootstrap-db.sql`, and they are the same as the local and CI fixtures. So the database credentials are only as private as the network position of the Postgres app (`<pg-app>.internal`). Whether that app also has a public address is not recorded in the repository.
- **The owner credential is in the API process.** The API process holds the owner credential. Fly secrets reach every process, and the API uses `DATABASE_ADMIN_URL` for test reset (TRUNCATE) and for the clock offset (`app/platform.py`). Code execution in the API process therefore has owner rights, including disabling the triggers.

**The harness without a key.** In test mode, `/system/test*` and `/tester/test*` take no key.

- `POST /system/test/setup` resets the whole database (`docs/tester_access.md`). The published keys allow the same through `POST /v1/test/reset`.
- `POST /tester/test/setup` makes the service POST to `<target_url>/test/setup` for any absolute http or https URL, with no address check. A failed call returns the target's message, or up to 500 characters of its body, in the error (`app/harness.py`).

**Reach of `/system`.** Section 3: the same routes and the same checks, under a second path.

**Webhooks.** In test mode a webhook URL may be any http or https address, including private and loopback addresses. Outside test mode only public https addresses are accepted (`app/webhooks.py`, `test_outside_test_a_hostname_resolving_to_a_private_address_is_refused`).

**CORS.** `CORS_ORIGINS = "*"` in `fly.toml`. Keys travel in a header, not a cookie, and no credentials mode is set.

**CI checks.** CI runs on every push and pull request:

- `ruff`, `ruff format --check` and `mypy` (strict)
- the unit and integration tests
- the acceptance gate (all 18 criteria)
- the HTTP runner, which includes the role matrix

There is no dependency vulnerability scan, no secret scan and no lock file (`docs/assurance_case.md` B7).

**Branch protection.** `main` has none and has no ruleset, so anyone with write access can push or merge without review or a passing CI run. `chain-heads` is protected by the ruleset "chain-head", which blocks deletion and non-fast-forward pushes and has no bypass actors. The reading was made through the GitHub API on 12 December 2026.

## 9. Threats, controls, evidence and residual risk

| Threat | Control | Evidence | Residual risk | LIM |
| --- | --- | --- | --- | --- |
| A caller uses a route of another role | Key digest lookup, `require(*roles)` | section 4 tests; security check | Keys are public, so the roles separate duties but do not keep anyone out | LIM-03 |
| A caller guesses a key by timing | Every digest compared with `hmac.compare_digest` | `app/auth.py` | none known | |
| Ledger entries are edited or deleted in the database | Layer 1; chain verify; nightly run; anchor | section 7 | The owner with the trigger disabled can rewrite a tail between anchors | LIM-04 |
| Mutable rows are edited by the application role | Revoke DELETE (0011); projection check for the replayed columns | `test_select_insert_and_update_are_still_held`, `test_projection_check_finds_each_edited_column` | `detected_at`, `retain_until`, harm field `confirmed_by` and `evidence`, and sample values can be changed undetected | LIM-26, LIM-27 |
| A record is erased early | 409 before `retain_until` | `test_nothing_is_erased_before_retain_until` | The application role can UPDATE `retain_until` and `record_key` directly | LIM-26 |
| Personal data is read from a database copy | Sealing with AES-256-GCM | section 6 tests | The keys sit beside the data, unwrapped | LIM-24 |
| A test reset hides tampering | `reset_count` on `/healthz`; reset-aware anchor | `test_a_raised_reset_count_with_a_tampered_export_fails` | A reset is explained only against the booked windows | LIM-17 |
| Anyone resets the deployment | Test mode only; bookings | `docs/tester_access.md` | No key needed through the harness; the published keys allow it too | LIM-03, LIM-17, LIM-31 |
| The service is used to reach other hosts | Webhook URL check outside test mode | `app/webhooks.py` tests | In test mode, webhooks and the tester's `target_url` reach any address | LIM-31 |
| The owner credential leaks through the API process | Fly secrets; no key logged | `app/platform.py` | Owner rights in the API process | LIM-32 |
| An unreviewed change reaches main | CI on pull requests | `ci.yml` | No branch protection: CI is not required | none |
| The anchor branch is rewritten | Ruleset "chain-head" | GitHub API | Repository admins can change the ruleset | none |
| A webhook address leaks from the export | Only `url_sha256` in the ledger | `test_webhook_registered_carries_url_sha256_not_url` | The `webhook` row holds the URL in clear | LIM-13 |

## 10. Known gaps

- **The application role can still UPDATE mutable rows.** It holds UPDATE on 13 tables:
  - `event`, `harm_field` and `metric_sample` (named in LIM-26)
  - `record_key`, so a key can be set to NULL without a RECORD_ERASED entry
  - `api_key`, `monitored_system`, `threshold_version` and six others

  Changes to columns the projection check does not replay go undetected.
- **The projection check is narrow (LIM-27).** It replays seven entry types and compares only the columns listed in section 7.
- **The owner credential is present in the API process** (section 8; LIM-32).
- **The harness and `/v1/test/*` are open on the deployment** because it runs in test mode with published keys. The harness has no key at all, and the tester's `target_url` has no address check (LIM-31).
- **`main` has no branch protection** (section 8).
- **No dependency scan, secret scan or lock file** (B7).
- **Backup retention is unknown (Q-6).** Erasure is therefore not known to be final.
- **No test pins the 404 of the harness routes outside test mode.** Only this model's check does.

## 11. Facts checked

Each quoted text is looked up, with whitespace squashed, in the file named.

| Claim | File | Quoted text |
| --- | --- | --- |
| Digest comparison | `app/auth.py` | `The key is hashed with SHA-256 and its hex digest is compared, with` `Every stored digest is compared, so the time taken does not depend on which key matched` |
| Harness gate | `app/api/harness_routes.py` | `def _require_test() -> None: if not config.is_test_environment(): raise not_found()` |
| Owner engine in the API process | `app/platform.py` | `def _admin_engine() -> Engine: return create_engine(config.database_admin_url(), poolclass=NullPool)` |
| Prefix rewrite | `app/main.py` | `if path.startswith(_SYSTEM_PROJECT_PREFIXES) or path == "/system/v1":` |
| Sealing | `app/personal_data.py` | `the record key of its event with AES-256-GCM` `so a sealed value cannot be moved to another event or another field` |
| Keys unwrapped | `app/personal_data.py` | `beside the data, unwrapped (D7): this gives erasure, not confidentiality.` |
| Erasure destroys the key | `app/personal_data.py` | `UPDATE record_key SET data_key = NULL, destroyed_at = :when` |
| Webhook check relaxed in test mode | `app/webhooks.py` | `check_url(url, any_address=config.is_test_environment(), resolve=resolve)` |
| No address check on the tester target | `app/harness.py` | `if parsed.scheme not in ("http", "https") or not parsed.netloc:` `message = body.strip()[:500]` |
| System setup resets | `app/harness.py` | `platform.reset()` |
| Published keys | `fly.toml` | `INGEST_KEY_SYS_42 =` `REVIEWER_KEY =` `VIEWER_KEY =` |
| CORS | `fly.toml` | `CORS_ORIGINS = "*"` |
| Fixed role passwords in the deploy script | `scripts/deploy-fly.sh` | `(same passwords as local compose fixtures)` |
| Chain head secrets per step | `.github/workflows/chain-head.yml` | `VIEWER_KEY: ${{ secrets.POD_VIEWER_KEY }}` `PUSH_TOKEN: ${{ github.token }}` |
| m7 lists thirteen mutable tables | `tools/m7_grants.sql` | `the thirteen mutable tables` `'record_key',` |
| No scans | `docs/assurance_case.md` | `No dependency vulnerability scan, no secret scan and no automated dependency update is configured.` |
| LIM-26 | `docs/assurance_case.md` | `The event, harm_field and metric_sample rows are not append-only: the application role can still UPDATE them` |
| LIM-27 | `docs/assurance_case.md` | `The projection check is narrow` |
| LIM-31 | `docs/assurance_case.md` | `In test mode the harness needs no key` |
| LIM-32 | `docs/assurance_case.md` | `The API process holds the owner credential` |
