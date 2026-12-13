# Context model

| | |
| --- | --- |
| Title | Context diagram: actors, external systems and the data that crosses each boundary |
| Label | Phase 6 final |
| Date | 12 December 2026 |
| Checked against | main at `ff567f5`; checks rerun at `d517931` on 13 December 2026 |
| Purpose | Who and what is outside the monitor, and exactly which data crosses each boundary. Supersedes `context-diagram-phase5.mmd`: it adds the other team's tester and the staff harness as separate actors, the Pod interface routes and the `/system/v1` prefix, Rule 7, the Fly platform and the deployer, and names the data on every edge. |

Source [phase6_context_diagram.mmd](phase6_context_diagram.mmd); images
[phase6_context_diagram.png](phase6_context_diagram.png) and
[phase6_context_diagram.svg](phase6_context_diagram.svg). The edge labels D1 to D11 are explained
in the table below, so the diagram stays legible.

![Context diagram](phase6_context_diagram.png)

## Boundary data

| Edge | From, to | Data that crosses | Authentication | Source |
| --- | --- | --- | --- | --- |
| D1 | Monitored system sys-42 to API | `POST /v1/metrics` body `{system_id, metric_name, metric_type, value, timestamp}`; answer 201 `{sample_id, flagged_event_id?}` (200 for a duplicate). Samples are pushed; the service never pulls. Our client is `tools/emit_metrics.py` | SYSTEM key bound to `sys-42` | `app/api/ingestion_routes.py`, `docs/metric_collection.md` |
| D2 | Reviewers to API (console or direct) | Event detail and audit, harm-field decisions and dispositions, report JSON or PDF (each successful read logged, Rule 7), submission record, erasure after `retain_until`, manual verification run, dashboard | REVIEWER key (`rev-1`; `rev-2` only when `REVIEWER_2_KEY` is set) | `app/api/*_routes.py` |
| D3 | Viewer to API | Event list and detail, audit trail, report listing, ledger export and verify, verification runs, dashboard; webhook registration `{url, event_types}` | VIEWER key | role matrix |
| D4 | Other team's tester to API | `/system/test`, `/system/test/setup` (a full reset), `/system/test/report`; project calls at `/system/v1/*` (prefix rewrite) or `/v1/*` with the published test keys | none on `/system/test*` (test mode only); test keys on `/v1` | `docs/tester_access.md`, `app/main.py` |
| D5 | Staff harness to API | The registry bases `/system` and `/tester`: setup, run, report; `GET /pod_spec.txt` | none (test mode only) | `app/api/harness_routes.py` |
| D6 | GitHub Actions (Chain head) to API | `GET /healthz` before and after `GET /v1/ledger/export`; the export stays in the runner's temporary directory | viewer key from the secret `POD_VIEWER_KEY` | `.github/workflows/chain-head.yml` |
| D7 | Fly.io to the system | The Docker image, the release command `prepare`, `[env]` settings from `fly.toml` and the Fly secrets `DATABASE_URL`, `DATABASE_ADMIN_URL`, `SUITE_BASE_URL` | Fly account of the deployer, Bhanu Adaveni | `fly.toml`, `scripts/deploy-fly.sh`, `docs/operations.md` |
| D8 | Worker to the compliance officer's receiver | HTTPS POST of `flag_notification` and `reminder` bodies: `notification_type`, `notification_id`, `event_id`, `system_id`, `type`, `detected_at`; reminders add `tier`, `assigned_at`, `deadline_utc`, `escalation_pct`, `due_at`. At least once, retries after 10, 30, 60, 120, 300 s | none (the URL is the receiver's secret, if any) | `app/notifications.py` `_body` |
| D9 | Reviewer to the market surveillance authority | The downloaded report, filed by hand outside the system; the system only records the submission | outside the system | `app/reports.py` `submit` |
| D10 | Our tester to the other team's system | Probes T-01 to T-08 (and M-01 to M-12 against our own system only) | the target's keys given at setup, else ours | `app/harness.py` |
| D11 | Chain head workflow to the `chain-heads` branch | `heads.jsonl` head, restart and new-series lines (counts, seq, hash, `reset_count`, `app_version`), pushed without force | `GITHUB_TOKEN` in the push step only | `tools/chain_head.py` |

Inside the boundary, the API and worker processes reach PostgreSQL 16 as the application role
`monitor_app`; `prepare`, reset, seed and the clock offset use the owner role `monitor_owner`
(see the security model). The console is static (`app/static`), served at `/ui/` by the API or
from Vercel, and calls the API with the user's key.

## What is not in the system

No identity provider; keys only. No e-mail: webhooks only (LIM-05). No live monitored-system
feed: our emitter sends the samples. Nothing is sent to an authority. Evidently is not
integrated. These are unchanged from Phase 5.
