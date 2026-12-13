# Monitoring model

| | |
| --- | --- |
| Title | Monitoring: every metric the service exposes or logs, who can see it, and what acts on it |
| Label | Phase 6 final |
| Date | 12 December 2026 |
| Checked against | main at `ff567f5`; checks rerun at `d517931` on 13 December 2026 |
| Purpose | One list of the service's metrics. `docs/operations.md` items 3 to 5 describe `/healthz`, the dashboard, the alerts and the nightly and anchor runs, but they do not list the notification latency and `within_bound`, the request log, the in-process counters, or the Chain head result. This model lists all of them together and separates what callers can read through the interface (customer-facing) from what is only in the logs or the process (internal). For what to do on each alert, `docs/operations.md` item 4 stays the runbook. |

**Check.** `python docs/models/consistency/check_models.py monitoring` checks four lists against the code
([consistency/monitoring.txt](consistency/monitoring.txt)). In the first two it reads `/healthz` and builds the
dashboard in-process against the database at head 0011.

- The `/healthz` field list (section 2).
- The dashboard field list (section 3).
- The alert codes and severities (section 4): it reads them from `app/ops.py`.
- The counters (section 6): it reads them from `app/observability.py`.

## 1. Overview

| Metric source | Who can read it | Refreshed | Acts on it |
| --- | --- | --- | --- |
| `GET /livez` | anyone, no key | per request | the Fly health check (every 15 s) and the Docker `HEALTHCHECK` |
| `GET /healthz` | anyone, no key | per request | the Chain head workflow (reads `reset_count` before and after the export); people; `scripts/fly-wake.sh` |
| `GET /v1/ops/dashboard` | REVIEWER, VIEWER | per request | people; the console |
| `GET /v1/ledger/verifications` | REVIEWER, VIEWER | after each nightly or manual run | people |
| Notification latency in `NOTIFICATION_DELIVERED` entries | REVIEWER, VIEWER (`GET /v1/ledger/export`) | per delivery | people; the acceptance tests |
| Chain head result: the workflow run and the `chain-heads` branch | anyone who can read the repository | daily 03:17 UTC, or by hand | people |
| Request log `api.request` | whoever reads the process output (the deployer, through Fly logs) | per request | people |
| Counters `api.counters` | same | per change | people |
| Worker and alert log lines (`worker`, `ops`, `ledger_ops`) | same | per event; alerts once per code and subject per UTC day | people |

There is no metrics endpoint for a scraper, no alert webhook (Q-8) and no paging.

## 2. `/healthz` fields

`/healthz` is 200, or 503 in two cases:

- when the sweeper has been quiet for more than 3 × `SWEEP_INTERVAL_SECONDS` (60 s by default)
- when the database is unreachable; then `version` is kept and the other fields are null or 0

Ledger integrity never makes it 503. `GET /livez` is `{ok: true}` and touches no database.

| Field | Meaning | Kind |
| --- | --- | --- |
| `sweeper_last_ran_seconds_ago` | Wall-clock seconds since the last gap sweep; null before the first one | internal health, exposed |
| `pending_deliveries` | Deliveries in PENDING | internal health, exposed |
| `oldest_pending_delivery_seconds` | Age of the oldest PENDING delivery on the application clock, from its notification's `created_at` | internal health, exposed |
| `overdue_escalations` | PENDING reminders more than 60 s past `due_at` | internal health, exposed |
| `version` | `APP_VERSION`, the seven-character commit the image was built from, or null | customer-facing |
| `last_verification` | `{finished_at, valid, head_check}` of the latest verification run of any trigger | customer-facing |
| `last_verification_age_seconds` | Wall-clock seconds since that run finished | customer-facing |
| `reset_count` | Test resets the database has seen (`platform_counter`) | customer-facing; read by the Chain head workflow |

## 3. Dashboard fields

`GET /v1/ops/dashboard` returns these fields in this order. It holds only ids, counts, codes and times: never a hash, payload value, key or webhook URL.

| Field | Meaning |
| --- | --- |
| `generated_at` | Wall-clock time of the response |
| `version` | as on `/healthz` |
| `environment` | `ENVIRONMENT` |
| `worker.sweeper_last_ran_seconds_ago` | as on `/healthz` |
| `worker.pending_deliveries` | as on `/healthz` |
| `worker.oldest_pending_delivery_seconds` | as on `/healthz` |
| `worker.failed_deliveries_24h` | FAILED deliveries whose last attempt was within 24 h of the application clock |
| `worker.overdue_escalations` | as on `/healthz` |
| `ledger.entries` | Number of ledger entries |
| `ledger.head_seq` | Highest `seq` |
| `ledger.last_verification` | The latest run: `run_id`, `trigger`, `started_at`, `finished_at`, `valid`, `entries_checked`, `first_mismatch`, `head_seq`, `head_check`, and `projection_mismatches` and `report_mismatches` as counts |
| `ledger.last_verification_age_seconds` | as on `/healthz` |
| `events.by_state` | Events per state: FLAGGED, UNDER_REVIEW, DISPOSITIONED, CLOSED |
| `events.open_gaps` | Monitoring-gap events not CLOSED |
| `deadlines.due_within_24h_unsubmitted` | DISPOSITIONED events due within 24 h without a submitted current report |
| `deadlines.passed_unsubmitted` | DISPOSITIONED events past the deadline without a submitted current report |
| `deadlines.passed_submitted` | DISPOSITIONED events past the deadline with one |
| `reports.assembled` | All report rows |
| `reports.submitted` | Report rows with a submission |
| `reports.superseded` | Report rows not bound to their event's latest disposition |
| `retention.past_retain_until_not_erased` | Events past `retain_until` and not erased |
| `retention.erased` | Erased events |
| `clock.simulated_time` | Application clock; test mode only |
| `clock.offset_seconds` | Simulated clock offset; test mode only |
| `alerts` | The alerts that hold now, each `{code, severity, since, detail}` (section 4) |

## 4. Alert rules

The dashboard computes the alerts on each call. The worker computes them on each iteration and logs each one once per code and subject per wall-clock UTC day, on the `ops` logger: ERROR for critical alerts, WARNING otherwise. The runbook is `docs/operations.md` item 4.

| Code | Severity | Condition |
| --- | --- | --- |
| A1 | critical | The latest verification run is invalid, `head_check` is REGRESSED, or it has a projection or report mismatch |
| A2 | warning | No verification run, or none for more than 26 hours (wall clock) |
| A3 | critical | `sweeper_last_ran_seconds_ago` above 3 × `SWEEP_INTERVAL_SECONDS` |
| A4 | warning | `oldest_pending_delivery_seconds` above `NOTIFY_MAX_DELAY_SECONDS` (900) |
| A5 | warning | `overdue_escalations` above 0 |
| A6 | critical | A DISPOSITIONED event past its deadline without a submitted current report |
| A7 | warning | A DISPOSITIONED event due within `ALERT_DEADLINE_WARNING_HOURS` (24) without one |
| A8 | warning | `failed_deliveries_24h` above 0 |
| A9 | info | `past_retain_until_not_erased` above 0 |

Not alerted:

- A notification with no matching webhook, which gets no delivery row (LIM-29).
- A late delivery that did succeed: it is logged and counted only.

## 5. Notification latency and `within_bound`

Each successful delivery appends a `NOTIFICATION_DELIVERED` entry. The payload holds `notification_id`, `webhook_id`, `attempt`, `latency_seconds` and `within_bound` (`app/notifications.py`).

- `latency_seconds` is the delivery time minus the event's `received_at`, in whole seconds on the application clock. For a reminder it is measured from the escalation's `due_at`.
- `within_bound` is `latency_seconds <= NOTIFY_MAX_DELAY_SECONDS` (900).

The bound judges lateness and never delays sending. A late delivery also does two things:

- logs `late delivery: notification_id=… webhook_id=… latency_seconds=… bound_seconds=…` at WARNING on the `worker` logger
- adds 1 to an in-process count (`notifications.late_delivery_count()`), which no route exposes

Callers read the latency from the ledger export (VIEWER or REVIEWER). Tests check only the label on a latency the test sets (LIM-28).

## 6. Counters and the request log

**Counters.** Each API process keeps these counters in memory (`app/observability.py`). They are lost on restart, they are not exposed by any route, and every change is logged as `{ts, level, counters}` on `api.counters`:

| Counter | Counts |
| --- | --- |
| `samples_accepted` | Metric samples stored |
| `duplicates` | Samples answered 200 as duplicates |
| `breaches` | Samples that opened a breach |
| `series_joins` | Samples that joined an open breach series |
| `4xx:<error_code>` | 4xx responses, per error code |

**Request log.** One JSON line per request on `api.request`, at INFO, or at ERROR for a 5xx. It holds:

- `ts`, `level`, `request_id`, `actor_id`, `method`, `path`, `status`, `duration_ms`
- `event_id`, `error_code` and the ingest `outcome`, when they apply

No header, body or query value is logged, so no key or webhook URL is.

## 7. Ledger verification result

The nightly run starts once per wall-clock UTC day from `NIGHTLY_VERIFY_HOUR_UTC` (default 2). A reviewer can also start a manual run with `POST /v1/ledger/verifications`. Each run stores one row in `ledger_verification_run`:

- `valid`, `entries_checked`, `first_mismatch`
- `head_seq` and `head_check`: FIRST_RUN, OK or REGRESSED
- `projection_mismatches` and `report_mismatches`

Readers see it in three places: `/healthz` (`last_verification`), the dashboard (`ledger.last_verification`) and `GET /v1/ledger/verifications`. A failing run raises A1 and also logs `alert: code=LEDGER_INTEGRITY …` once on `ledger_ops`.

## 8. Chain head result and reset count

The Chain head workflow logs `reset_count=… version=…` from `/healthz`. A run that passes appends lines to `heads.jsonl` on `chain-heads`. Each head line records:

- `app_version`
- `seq`
- `recorded_at`
- the verify result
- `reset_count`

A restart line records `old_reset_count` and `new_reset_count`, and the run prints a warning that names the number of resets. A run that fails commits nothing. Its failure, such as `anchor: MISMATCH`, "reset during download, run again" or "reset_count went backwards", appears only as the failed workflow run.

**Last reading** (12 December 2026, through the GitHub API; the deployed service was not called). Run 49010509433 was scheduled and succeeded. It appended a restart line (reset count 0 to 200) and a head line with `app_version` `83071fc`, `seq` 3 and `reset_count` 200. No step in `chain-head.yml` notifies anyone of a failure, and the repository does not record who watches the workflow's runs.
