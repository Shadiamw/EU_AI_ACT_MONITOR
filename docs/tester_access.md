# Tester access: the /system and /tester harness

Written from the code (`app/api/harness_routes.py`, `app/harness.py`, `app/main.py`, `fly.toml`).

**Registry bases.** System: `https://eu-ai-act-monitor-api.fly.dev/system`. Tester: `https://eu-ai-act-monitor-api.fly.dev/tester`. Testers append `/test`, `/test/setup`, `/test/run` and `/test/report`; `/test/run` exists on the tester base only.

**Access.** The harness needs no key. It exists only when `ENVIRONMENT=test`; otherwise every harness path is 404. System setup resets the whole database (`platform.reset()`: tables emptied, seed reinstalled, clock offset 0, `reset_count` + 1).

| Base | Method and path | Requires | Returns |
| --- | --- | --- | --- |
| both | `GET` or `POST /test` | nothing | 200 `{service, ready, endpoints}` |
| /system | `POST /test/setup` | `session_id`; optional `setup` object | 201 `{session_id}`; 400 without `session_id` or with a non-object `setup`; 409 if that `session_id` exists or another session is active |
| /system | `GET /test/report?session_id=` | the id of a set-up session | 200 `{session_id, coverage: {code}}` (`code` is `{covered: null, total: null, basis}`: no instrumentation); 400 without the id; 404 unknown |
| /tester | `POST /test/setup` | `target_url`, an absolute http(s) URL of a system base; optional `setup` object | 201 `{session_id}`, after calling the target's `POST /test/setup` with that id; 400 without `target_url`, with a relative URL or with a non-object `setup`; an error from the target's setup is passed on with its status and source |
| /tester | `POST /test/run` | `{session_id}` | 200 with the report; 400 without the id; 404 unknown; 409 if running or already finished; 500 with source `tester` if the run aborts |
| /tester | `GET /test/report?session_id=` | the id | 200 `{session_id, target_url, results, coverage}`; 409 before the run has ended; 400 or 404 as above |

A system session stays active from its setup until `SESSION_IDLE_SECONDS` (default 600) pass without activity on it, counted from its setup, its last `GET /test/report` on `/system` and, for our own tester, its last test step (`app/harness.py`, `SystemSession.active` and `_touch_system`). It ends at once only when our own tester runs against our own system with the same `session_id`, because only then does this service see the run finish or abort (`_end_system`). After a run by another team's tester, this service never learns that the run has ended, so the session stays active and every other `POST /test/setup` on `/system` is answered 409 until the idle window has passed. A run of our tester against another server opens no session here. Testers should allow about ten minutes between runs against this system. Sessions are held in the service's memory, so a restart or redeploy also ends them. Harness errors are `{message, source}`, where `source` names the side that failed (`system`, `tester`, `communication`; `unknown` for a malformed body). Each result row is `{test_id, outcome, message}`, plus `source` on an error. Tester setup may also carry `ingest_key`, `reviewer_key` and `viewer_key` for the target; without them the tester uses this deployment's own keys. Our tester sends the keys it holds to the target: the viewer key on T-03 to T-05, the ingest key on T-06 and the reviewer key on T-07. For each of `ingest_key`, `reviewer_key` and `viewer_key` missing from the tester setup body (at its top level or in its `setup` object), it sends this deployment's own key to the target.

**Checks the tester runs.** Every run: T-01 health (`/livez`, or `/healthz` when `/livez` is 404), T-02 ledger verify without a key (401 expected), T-03 ledger verify with the viewer key, T-04 event list, T-05 unknown event (404), T-06 an empty metrics body, T-07 test reset, T-08 the system's code coverage. When the target is the same team (this deployment's own `/system`, or a URL in `SAME_TEAM_SYSTEM_URLS`), M-01 to M-12 run between T-07 and T-08 and the report adds `coverage.model`.

**Pod specification.** `GET /pod_spec.txt` serves the repository's `pod_spec.txt` without a key. It lists the routes and the requirements (REQ-01 to REQ-15) but no acceptance-criterion ids. It is the Phase 3 base text; the agreed changes are in `docs/contract/pod_contract_phase5.md`.

**Pod interface routes.** `GET /v1/meta`, `GET /v1/me`, `GET /v1/test/clock` and the `/system/v1` prefix exist; see [docs/phase6/pod_interface_decisions.md](phase6/pod_interface_decisions.md). `GET /v1/meta` reports `interface_version` `1.0.0-draft` and `phases` [3, 4, 5]; `interface_version` and `phases` are fixed in the code and were not updated for Phase 6; the build is identified by `build`.

**Unknown paths and wrong methods (proposed, not agreed).** An unknown path, and a known path called with a method it does not have, both return 404 `{"error_code":"NOT_FOUND","message":"resource not found"}`. The service never returns 405.

**Keys.** The product test keys are set in the deployment settings (`fly.toml` `[env]`: `INGEST_KEY_SYS_42`, `REVIEWER_KEY`, `VIEWER_KEY`). No value is given here. There is no admin role. Where a tester's configuration asks for an admin key, use `REVIEWER_KEY` (proposed, not agreed).

**Chain report.** No signed chain report is produced. The Chain head workflow stores chain heads unsigned, in `heads.jsonl` on the `chain-heads` branch; the external rerun is `GET /v1/ledger/export` with `tools/verify_ledger.py`.

**Open point, not resolved here.** Decision 342 in `docs/decisions.md` says the registry's pod-specification link must point to a document that lists the criteria; `pod_spec.txt` does not. In the repository, `docs/traceability.md` lists the acceptance criteria AC-01 to AC-18.
