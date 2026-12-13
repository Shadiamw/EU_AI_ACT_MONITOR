# Architecture and component dependencies

| | |
| --- | --- |
| Title | Architecture: components, the modules in each, and what depends on what |
| Label | Phase 6 final |
| Date | 12 December 2026 |
| Checked against | main at `ff567f5`; checks rerun at `d517931` on 13 December 2026 |
| Purpose | The components of the two processes (API and worker) and of the shared domain code: the API routes, the worker and gap sweeper, the notification outbox, the ledger, the projection check, the harness, the console and the operations routes; which modules make up each; and the dependencies between them, taken from the imports under `app/`. No earlier phase had an architecture model with dependencies; this is new. |

Source [phase6_architecture.mmd](phase6_architecture.mmd); images
[phase6_architecture.png](phase6_architecture.png), [phase6_architecture.svg](phase6_architecture.svg).

![Architecture](phase6_architecture.png)

**Check.** `python docs/models/consistency/check_models.py architecture` maps every module under
`app/` to the component of section 2, reads each module's imports, and compares the component
dependencies with section 3 ([consistency/architecture.txt](consistency/architecture.txt)). The
first run, on the first draft of this model, found six wrong or missing edges; they are kept in
[consistency/architecture_first_run.txt](consistency/architecture_first_run.txt) and fixed here.

## 1. Processes and components

| Component | What it does | Runs in |
| --- | --- | --- |
| API | FastAPI app (`app/main.py`): the `/v1` routes, `/healthz`, `/livez`, `/pod_spec.txt`, the console mount `/ui`, the middleware (the `/system` prefix rewrite, CORS, the request log, the 500 handler) | API process (`python -m app.runtime api`, uvicorn on port 8000) |
| Operations | `GET /v1/ops/dashboard`, `GET` and `POST /v1/ledger/verifications`; the alert rules A1 to A9 and the alert step | API process (routes), worker (alert step) |
| Harness | `/system/test*` and `/tester/test*`, sessions, our tester's probes T-01 to T-08 and M-01 to M-12, the coverage model | API process |
| Auth | Bearer key to principal, `require(*roles)` | API process |
| Ingestion | `POST /v1/metrics`: store the sample, compare with the threshold, open or join a breach series, flag | API process |
| Review | Event summaries and detail, the review start, harm-field pre-fill and decisions | API process |
| Dispositions | Tiers, rationale rules, revisions, the deadline engine | API process |
| Escalations | The 50/80/100 percent plan and firing (`fire_due`) | worker; API (clock advance) |
| Outbox | Notification rows, delivery rows, the delivery pass, webhook registration and the HTTPS POST | worker; API (registration, clock advance) |
| Sweeper | The gap sweep: open a gap event after missed intervals, close it on the next sample | worker; API (ingestion, clock advance) |
| Reports | Assembly, rendering (JSON, PDF), storage, submission, listing, the stored-byte check | API process; worker (nightly check) |
| Records | Retention and erasure; per-event sealing keys | API process |
| Ledger | `ledger.append` under the advisory lock, canonical form and hash, verify, read, `audit.record_view` | both |
| Projection | The projection check and the nightly or manual verification run | worker (nightly), API (manual) |
| Platform | Test reset, clock offset and advance, the in-service suite runner | API process |
| Worker | The loop: sweeper every `SWEEP_INTERVAL_SECONDS`, reminders, deliveries every `DELIVERY_POLL_SECONDS`, nightly verification, alert step; the `/healthz` worker values | worker process (`python -m app.runtime worker`) |
| Runtime | Container entrypoint: `prepare`, `api`, `worker` | each container |
| Console | Static HTML and JavaScript in `app/static`; calls the API with the user's key; no Python | the user's browser (served at `/ui/` or by Vercel) |
| Shared | Settings, database engine, errors, formats, JSON output, logging and counters, the application clock | both |

## 2. Module map

| Component | Modules |
| --- | --- |
| API | `app`, `app.main`, `app.api`, `app.api.discovery_routes`, `app.api.disposition_routes`, `app.api.erasure_routes`, `app.api.health_routes`, `app.api.ingestion_routes`, `app.api.ledger_routes`, `app.api.report_routes`, `app.api.test_routes`, `app.api.webhook_routes` |
| Operations | `app.api.ops_routes`, `app.ops` |
| Harness | `app.api.harness_routes`, `app.harness`, `app.harness_model` |
| Auth | `app.auth` |
| Ingestion | `app.ingestion`, `app.evidence` |
| Review | `app.events`, `app.review` |
| Dispositions | `app.dispositions`, `app.deadlines` |
| Escalations | `app.escalations` |
| Outbox | `app.notifications`, `app.webhooks` |
| Sweeper | `app.gaps` |
| Reports | `app.reports`, `app.report_render`, `app.report_template` |
| Records | `app.retention`, `app.personal_data` |
| Ledger | `app.ledger`, `app.ledger.service`, `app.ledger.canonical`, `app.ledger.verify`, `app.ledger.read`, `app.audit` |
| Projection | `app.ledger_ops` |
| Platform | `app.platform`, `app.suite_runner` |
| Worker | `app.worker` |
| Runtime | `app.runtime` |
| Shared | `app.config`, `app.db`, `app.errors`, `app.formats`, `app.jsonout`, `app.observability`, `app.clock` |

## 3. Dependencies

A row lists the components whose modules the row's component imports (Shared left out: every
component uses it). Cycles are real: `Review` and `Dispositions` import each other
(`app/events.py` reads the disposition history, `app/dispositions.py` uses the review checks),
and `Escalations` and `Dispositions` likewise.

| Component | Depends on |
| --- | --- |
| API | Auth, Dispositions, Harness, Ingestion, Ledger, Operations, Outbox, Platform, Records, Reports, Review, Worker |
| Operations | Auth, Escalations, Projection, Worker |
| Harness | Platform |
| Ingestion | Review, Sweeper, Outbox, Ledger, Auth |
| Review | Dispositions, Auth |
| Dispositions | Review, Escalations, Records, Ledger, Auth |
| Escalations | Dispositions, Outbox, Ledger |
| Outbox | Ledger |
| Sweeper | Outbox, Ledger |
| Reports | Dispositions, Review, Records, Ledger, Auth |
| Records | Ledger, Auth |
| Ledger | Auth |
| Projection | Reports, Review, Ledger |
| Platform | Escalations, Sweeper, Outbox, Projection |
| Worker | Sweeper, Escalations, Outbox, Projection, Operations |
| Runtime | Platform, Worker |
| Auth | none |

## 4. Notes on the dependencies

- **The ledger is the sink.** Every component that changes state appends through
  `ledger.append`, in the caller's transaction, under one advisory lock (`LEDG`); the ledger
  depends on no domain component, only on Auth (`app/audit.py` takes the caller's principal to
  record a view).
- **The outbox decouples delivery.** Ingestion, the sweeper and escalations only insert
  notification and delivery rows; only the worker's delivery pass (and a test clock advance)
  makes the HTTPS call.
- **The projection check reads, never writes.** It replays the ledger and compares with the
  event, disposition, harm-field and report rows; results go to `ledger_verification_run`.
- **The API also runs worker steps.** `POST /v1/test/clock/advance` runs the sweeper, reminders
  and deliveries in the API process (Platform), and `/healthz` reads the worker values (API to
  Worker).
- **Operations reads the worker and the reminders.** The dashboard and the alert rules read the
  worker heartbeat values (`app.worker`) and the pending reminders (`app.escalations`); the
  verification routes call the projection check.
- **The harness resets through the platform.** A system setup calls `platform.reset()` with the
  owner role.
- **The console has no server-side code** and depends only on the API's HTTP interface.
- **Tools outside `app/`.** `tools/verify_ledger.py` and `tools/chain_head.py` use only the
  standard library and read an export; `tools/seed_part1.py` is imported by the runtime for the
  seed; `tools/emit_metrics.py` calls `POST /v1/metrics` over HTTP.
