# Operations note (Phase 6)

The operations note of Phase 5 spec 7.5 (Part 3). The ten headings are pinned by the spec. Facts
about deployment are read from `origin/main` at `d9205f2` (`fly.toml`, `scripts/deploy-fly.sh`,
`scripts/fly-wake.sh`, `scripts/fly-sleep.sh`, `scripts/cloud-bootstrap-db.sql`); anything not
read from the repository or checked by a run is marked **UNVERIFIED**. Secret values and keys are
never written here, only their names (item 10).

## 1. Processes and where they run

The image (`Dockerfile`, entrypoint `python -m app.runtime`) has three commands:

| Command | What it does |
| --- | --- |
| `prepare` | Waits for PostgreSQL, migrates to the script head as the owner role, installs the seed fixtures. |
| `api` | Waits until the database is at the head, seeds again (no-op when present), serves the API on port 8000. |
| `worker` | Same wait and seed, then the worker loop: gap sweeper, escalations, deliveries, the nightly verification (item 5) and the alert step (item 4). |

The webhook **sink** (`tools/webhook_sink.py`, port 8765) is a test receiver. It runs in the
compose stack only.

| Where | What runs |
| --- | --- |
| Fly.io (`fly.toml` on main) | App `eu-ai-act-monitor-api`: processes `api` and `worker`, one `shared-cpu-1x` 512 MB machine each; `prepare` as the release command. PostgreSQL is a separate Fly Postgres app (`eu-ai-act-monitor-db` by default in `scripts/deploy-fly.sh`). No sink. |
| Vercel | The static console only (`vercel.json` builds `web/` from `app/static` with `scripts/vercel-build.mjs`; `scripts/deploy-vercel.sh`). It needs `API_BASE_URL` and runs no Python, database or worker. |
| Docker Compose (local and CI) | `postgres` (16), `migrate` (`prepare`), `api`, `worker` and `sink`. CI's `image` job starts this stack with `docker compose up -d --build --wait`. |
| GitHub Actions | `ci.yml` (tests and checks) and `chain-head.yml` (item 5). |

## 2. Release process and version

**What main holds (read from `origin/main` at `d9205f2`).** Decision 295: the OD-1 premise of the
spec (deployment config only on `development-deploy`) was overtaken, because main now carries the
Fly config and scripts. `development-deploy` was not read (hard rule); whether deploys are still
made from it is **UNVERIFIED**.

- `fly.toml`: `app = "eu-ai-act-monitor-api"`, `primary_region = "iad"`. `[processes]`
  `api = "api"` and `worker = "worker"`. `[deploy] release_command = "prepare"`, so every deploy
  migrates before the new machines start. `[http_service]`: internal port 8000, HTTPS forced,
  `auto_stop_machines = "off"`, `auto_start_machines = true`, `min_machines_running = 1`,
  for the `api` process only. Health check: `GET /livez` every 15 s, timeout 5 s, grace period
  30 s (the file's comment: `/healthz` can return 503 when the sweeper is stale, which Fly would
  treat as down). `[[restart]] policy = "always"`, 10 retries. `[env]` sets
  `ENVIRONMENT = "test"`, the published test keys, `SUITE_BASE_URL`, `TESTER_TARGET_URL`,
  `LOCK_TIMEOUT`, `LOG_LEVEL`, `CORS_ORIGINS` and the deadline and escalation settings. `[build]`
  is empty: no build argument is set there.
- `scripts/deploy-fly.sh`: needs `fly auth login`. Creates the app (`FLY_APP`, default
  `eu-ai-act-monitor-api`) and a single-node Fly Postgres app (`FLY_POSTGRES_APP`, default
  `eu-ai-act-monitor-db`, region `FLY_REGION`, default `iad`, `shared-cpu-1x`, 1 GB volume) if
  they do not exist; attaches the database; opens `fly proxy 15432:5432`; runs
  `scripts/cloud-bootstrap-db.sql` through `fly postgres connect`; sets the Fly secrets
  `DATABASE_URL`, `DATABASE_ADMIN_URL` (both to `<pg-app>.internal:5432/monitor_test`) and
  `SUITE_BASE_URL`; then runs `fly deploy -a "$APP" --ha=false --build-arg GIT_SHA="$GIT_SHA"`
  (line 66) and prints the API URL. The build argument and the clean-checkout check on lines 8
  to 13 were added by Phase 6 Part 1 Rule 9, so they are not in `d9205f2`; see "Deploying with a
  version" below.
- `scripts/cloud-bootstrap-db.sql`: idempotent; creates the login roles `monitor_owner` and
  `monitor_app` if missing, the database `monitor_test` owned by `monitor_owner`, makes
  `monitor_owner` the owner of schema `public`, revokes `CREATE` on it from `PUBLIC`, and grants
  `USAGE` and `CONNECT` to the app role.
- `scripts/fly-wake.sh`: starts the Postgres, API and worker machines by machine id (defaults
  are written in the script; `FLY_*_MACHINE` overrides them) and polls `/healthz` for up to
  120 s until it returns 200.
- `scripts/fly-sleep.sh`: stops the worker, API and Postgres machines. **While they are stopped
  there is no sweeper, no reminder (LIM-08), no nightly verification (alert A2 after 26 hours),
  and the anchor workflow fails at the download step**, because the export needs the database.
  Whether `auto_start_machines = true` would start the API machine for the workflow's request is
  **UNVERIFIED**; the Postgres machine is in another app and stays stopped, so the download
  fails either way.

**Version at the last check.** These are dated readings from the nightly Chain head workflow,
which logs `reset_count` and `version` from `/healthz`. Runs 3 to 17 logged version `767d657`;
run 11, on 1 December 2026 at 21:30 UTC (id 46749580769), logged `reset_count=190`. Run 18, on
9 December 2026 at 16:59 UTC (id 48355990732), logged `reset_count=200 version=ea9ecb2`, and it
failed at its anchor step with `anchor: MISMATCH seq=3`, the same failure as runs 3 to 17.
Commit ea9ecb2 is not on main; `phase6-integration` carries the same two route commits as
patch-equivalent copies with new hashes, e0194bb and 943c868
(`docs/phase6/pod_interface_decisions.md`). Runs 19 and 20 failed. Run 21, on 12 December 2026
(id 49010509433), was green and logged `version=83071fc` (item 5, the note of 12 December 2026);
the live state after run 21 is not recorded here. The deployer is Bhanu Adaveni.

**Deploying with a version.** After the merge into main, the redeploy uses the direct command,
not the whole script (Phase 6 specification, section 5):

```
fly deploy -a eu-ai-act-monitor-api --ha=false --build-arg GIT_SHA="$(git rev-parse HEAD | cut -c1-7)"
```

`eu-ai-act-monitor-api` is the default of `APP` in `scripts/deploy-fly.sh` (line 16). Run the
command from the root of a clean checkout of the merged main commit, so that the seven characters
come from HEAD of that checkout. The direct command bypasses the script's own dirty-tree check, so
before running it, check by hand that `git status --porcelain` prints nothing, untracked files
included. The Dockerfile's `ARG GIT_SHA` becomes `ENV APP_VERSION` (Dockerfile lines 6 and 7),
which `/healthz` and the dashboard report as `version` (decision 295). After the redeploy,
`GET /healthz` must report those same seven characters as `version`, and every manual check is
recorded against that version; whoever redeploys reads it there. Null or any other value means
the image was not built from that checkout with the argument.

**What the redeploy changes, and the notice.** The redeploy does two things at one time, and the
redeploy notice to the other team must give that time and name both:

1. It switches report reads from appending nothing to appending EVENT_VIEWED for each successful
   read (Rule 7, row A8). The version that Chain head run 18 logged on 9 December 2026,
   ea9ecb2, does not contain Rule 7.
2. It applies migration 0011, which revokes DELETE from the application role on twelve tables
   (event, harm_field, metric_sample and nine others). No code path deletes rows as the
   application role, so no request changes behaviour; a direct DELETE by that role fails with
   a permission error. UPDATE is not changed (LIM-26 in [assurance_case.md](assurance_case.md)).

Every deploy runs `prepare` (below), which re-seeds the keys and sets the simulated clock offset
to 0 (`app/runtime.py`, `prepare` calls `seed(reset_clock=True)`). So the notice must also say,
for testers who use the test clock, that the clock offset goes back to 0 at that time and that
any clock advance made before it is gone.

How the migration runs, read from `fly.toml` and `app/runtime.py` on 10 December 2026, without
running anything against Fly: `fly deploy` runs the release command `prepare`
(`[deploy] release_command`) before the new machines start. `prepare` waits for PostgreSQL,
runs `alembic upgrade head` as the owner role from `DATABASE_ADMIN_URL`, which applies 0011 with
the role name taken from `DATABASE_URL`, and then installs the seed fixtures and sets the
simulated clock offset to 0. The new `api` and `worker` processes wait until the database is at
their head, 0011, before they start. `scripts/deploy-fly.sh` runs no migration itself: it sets
the secrets and calls `fly deploy`, so the release command does it. The deploy never runs a
downgrade.

Before a deploy that adds migrations, back up the database (item 7): an image at an older head
cannot start on a newer database (next paragraph).

**Rolling back after migration 0011.** An older image cannot start against a database at 0011.
Its `prepare` stops with `Can't locate revision identified by '0011'`, because the older image
has no 0011 file, and its `api` and `worker` processes wait for head 0010 and stop after 120
seconds with "migrations did not reach 0010". Both were shown on 10 December 2026 with the code
of 767d657 and of ea9ecb2 on a local database
([rollback_run.txt](evidence/migration_0011/rollback_run.txt)). So a rollback is two steps, in
this order:

1. Downgrade the deployed database to 0010 first, while the current release still runs. Use a
   machine of the current release: only its image holds the 0011 file, and its environment holds
   both connections from the Fly secrets. From `/app` run the same call that `prepare` makes,
   with `downgrade` in place of `upgrade`:
   `python -c 'from alembic import command; from app.runtime import _alembic_config; command.downgrade(_alembic_config(), "0010")'`.
   Alembic then connects as the owner role from `DATABASE_ADMIN_URL` (`migrations/env.py`), and
   the migration takes the application role's name from `DATABASE_URL`, exactly as `prepare`
   does. According to these documents the owner connection exists only as the Fly secret
   `DATABASE_ADMIN_URL` of the app, set by `scripts/deploy-fly.sh` (the table of secrets
   below). The documents name the deployer, Bhanu Adaveni, as the person who deploys and who
   connects to the deployed database for M7; they name no other holder. No value is written
   here.
2. Deploy the previous image: from a clean checkout of the commit that `/healthz` reported as
   `version` before the redeploy (write it down before redeploying), run the direct command of
   "Deploying with a version". Its `prepare` finds the database at 0010 and migrates nothing,
   then re-seeds the keys and sets the clock offset to 0, as every deploy does.

The downgrade only grants DELETE back to the application role on the twelve tables that 0011
revoked. It changes no data: on 10 December 2026 the row count and a digest of every row of
`ledger_entry`, `event`, `harm_field`, `metric_sample`, `disposition` and `report` were the same
before and after it. Nothing in the repository or the workflows runs a downgrade against the
deployed database: `prepare` only upgrades, `scripts/deploy-fly.sh` runs no migration, and the
only downgrades are in the test suite, which CI runs against its own local PostgreSQL and which
never runs in a service (`app/suite_runner.py` runs only `tests/acceptance` with
`--confcutdir=tests/acceptance`).

**The ledger after a rollback.** The older code accepts the EVENT_VIEWED entries that Rule 7
appends for report reads. Rule 7 appends them through `audit.record_view`, the same call the
event-detail view already made on main, with the same shape: the reader as actor, the event as
subject and an empty payload. On main at 767d657 and on ea9ecb2, EVENT_VIEWED is one of the
allowed entry types in `app/ledger/canonical.py`, the chain check of `app/ledger/verify.py`
checks only the sequence, the link and the hash, and the projection check in
`app/ledger_ops.py` replays only the seven entry types that shape the rows and skips every other
type. `app/ledger`, `app/ledger_ops.py` and `tools/verify_ledger.py` are the same on main,
ea9ecb2 and this branch. On a local database on 10 December 2026, the current code wrote 13
entries, five of them EVENT_VIEWED, four from report reads. After the downgrade, the code of
767d657 and of ea9ecb2 each gave `valid: true` for all 13 from `GET /v1/ledger/verify`, from
`verify_ledger`, from its own `tools/verify_ledger.py` on the export, and from a full
verification run, with no projection or report mismatch; the event, its audit trail, the export
and the report were all served. A rollback therefore keeps the chain valid. It turns Rule 7 off
again: after it, report reads append nothing, and a rollback to 767d657 also removes the Pod
interface routes and the `/system/v1` prefix. The rollback notice must say so.

**The whole script is for a first deploy only.** Besides deploying, `scripts/deploy-fly.sh`
attaches the database, re-runs the role setup in `scripts/cloud-bootstrap-db.sql` and sets the
three Fly secrets. The effect of running it again on the live deployment is unknown, so it is
not part of the redeploy. When it is run for a later first deploy, it passes
`--build-arg GIT_SHA="$GIT_SHA"` with the first seven characters of `git rev-parse HEAD` (lines
13 and 66), and before any Fly call (the first is `fly auth whoami` on line 20) it stops with
"the working tree has uncommitted changes; commit them before deploying" whenever
`git status --porcelain` prints anything, untracked files included (lines 8 to 12).

**After the documents-only merge.** Phase 6 plans a second merge into main that carries only the
stage 2 results (Phase 6 specification, decision D5 and Part 3 Rule 15). After it, main is one
commit ahead while `/healthz` still shows the earlier commit. That is expected and needs no
redeploy: the image copies only `pyproject.toml`, `alembic.ini`, `app`, `migrations`, `tools`,
`tests`, `scripts` and `pod_spec.txt` (Dockerfile lines 11 to 17). Since 83071fc, main has
changed two files that the image copies, and no other: `tests/phase6/test_documents.py` (pull
request 26) and `tools/m7_grants.sql` (pull request "Phase 6: Documentation sync"). Neither is
imported or run by the service: the in-service suite runs only `tests/acceptance`
(`app/suite_runner.py`), and `tools/m7_grants.sql` is run by hand for check M7. So
`git diff 83071fc origin/main --stat` shows documents plus those two files, and the service built
from main behaves as the one built from 83071fc.

**Health-check path.** Fly checks `GET /livez`, which answers 200 while the process serves HTTP
and touches no database. `GET /healthz` is 503 when the database is unreachable or the sweeper
has gone quiet for more than 3 × `SWEEP_INTERVAL_SECONDS`, so as a Fly check it would restart
the API for a worker or database problem. Neither path checks ledger integrity: a tampered
ledger is not fixed by a restart, so it is an alert (A1), never a failed health check (spec 6.5).

## 3. Health signals

The full list of metrics is [docs/models/phase6_monitoring_model.md](models/phase6_monitoring_model.md).

**`GET /healthz`** (no key; 200, or 503 as above). The first four fields are unchanged from
Phase 4; the last four are Phase 5 (spec 6.5).

| Field | Meaning |
| --- | --- |
| `sweeper_last_ran_seconds_ago` | Wall-clock seconds since the gap sweeper last ran; null before its first run. Above 3 × `SWEEP_INTERVAL_SECONDS` gives 503 and alert A3. |
| `pending_deliveries` | Notification deliveries not yet delivered or failed. |
| `oldest_pending_delivery_seconds` | Age of the oldest pending delivery, or null. Above `NOTIFY_MAX_DELAY_SECONDS` raises A4. |
| `overdue_escalations` | Reminders past due and not fired. Above 0 raises A5. |
| `version` | `APP_VERSION` from the image build (item 2), or null. |
| `last_verification` | `{finished_at, valid, head_check}` of the latest verification run of any trigger, or null before the first run. |
| `last_verification_age_seconds` | Whole wall-clock seconds since that run finished, or null. |
| `reset_count` | How many `POST /v1/test/reset` calls the database has seen (`platform_counter`). |

When the database is unreachable the 503 body keeps `version` and sets the other three Phase 5
fields to null (decision 306).

**`GET /v1/ops/dashboard`** (REVIEWER or VIEWER; SYSTEM 403; no key 401). Ids, counts, codes and
timestamps only, never a payload value, hash, webhook URL or rationale.

| Field | Meaning |
| --- | --- |
| `generated_at` | Wall-clock time of the response. |
| `version`, `environment` | `APP_VERSION` (or null) and `ENVIRONMENT`. |
| `worker.*` | The four `/healthz` worker values plus `failed_deliveries_24h`: FAILED deliveries whose last attempt (the `NOTIFICATION_FAILED` entry) is within 24 hours of the application clock (decision 307). |
| `ledger.entries`, `ledger.head_seq` | Count and highest seq of the ledger. |
| `ledger.last_verification` | The latest run: run id, trigger, times, the three verify fields, head seq and check, and the projection and report mismatches as counts. No hash (decision 313). |
| `ledger.last_verification_age_seconds` | As on `/healthz`. |
| `events.by_state` | Count of events per state (FLAGGED, UNDER_REVIEW, DISPOSITIONED, CLOSED). |
| `events.open_gaps` | Monitoring-gap events not CLOSED. |
| `deadlines.due_within_24h_unsubmitted` | DISPOSITIONED events due within 24 hours with no submitted report bound to the latest disposition. |
| `deadlines.passed_unsubmitted`, `passed_submitted` | DISPOSITIONED events past their deadline, without and with such a submission. |
| `reports.assembled`, `submitted`, `superseded` | Three independent totals: all report rows, rows with a submission, rows not bound to their event's latest disposition (decision 313). |
| `retention.past_retain_until_not_erased`, `erased` | Events past `retain_until` and not erased; events erased. |
| `clock` | `{simulated_time, offset_seconds}`; present only when `ENVIRONMENT=test`. |
| `alerts` | The alerts that hold now (item 4), each `{code, severity, since, detail}`. |

Tables that are not on a branch yet (Part 1's `report` and `report_submission`, Part 2's
`event.erased_at`) count as zero there (decision 305).

## 4. Alerts A1 to A9

Alerts are computed on each dashboard call and by the worker's alert step after the nightly step
in every worker iteration. The worker logs each alert once per code and subject per wall-clock
UTC day on the `ops` logger: `alert: code=<code> <name>=<value> …`, at ERROR for critical and
WARNING otherwise. The day's memory is in process, so a worker restart can repeat a line
(decision 309). There is no alert webhook (Q-8). `now` is the application clock (`clock.now()`)
except where the wall clock is named.

| Code | Severity | Condition | `since` | What to check, what to do |
| --- | --- | --- | --- | --- |
| A1 | critical | Latest verification run invalid, `head_check = REGRESSED`, or any projection or report mismatch | The run's `finished_at` | Treat as tampering until shown otherwise; follow the tamper response below. |
| A2 | warning | No verification run for more than 26 hours (wall clock), or no run at all | 26 h after the last run (null with no run) | Is the worker running (`sweeper_last_ran_seconds_ago`)? Were the machines stopped (item 2)? Check the worker log for `nightly verification failed`. Run one by hand (item 5). |
| A3 | critical | `sweeper_last_ran_seconds_ago > 3 × SWEEP_INTERVAL_SECONDS` (wall clock) | When the bound was crossed | The worker is down or stuck: check `fly status` and the worker log, restart the worker machine. `/healthz` is 503 meanwhile. |
| A4 | warning | `oldest_pending_delivery_seconds > NOTIFY_MAX_DELAY_SECONDS` (900) | When the bound was crossed | Receiver unreachable or worker behind: check the webhook receiver and the delivery log lines. |
| A5 | warning | `overdue_escalations > 0` | When the first one became overdue | Usually machines were stopped (LIM-08); reminders fire late on wake. Check the worker is running. |
| A6 | critical | A DISPOSITIONED event whose deadline has passed has no submitted report bound to its latest disposition | The deadline | The reporting deadline is missed: assemble and submit the report now, and tell the team. For an erased event it cannot clear (item 6). |
| A7 | warning | A DISPOSITIONED event due within `ALERT_DEADLINE_WARNING_HOURS` (default 24), not yet passed, with no submitted current report | The deadline less the window | Assemble and submit the report before the deadline. After the deadline only A6 holds (decision 313). |
| A8 | warning | `failed_deliveries_24h > 0` | The earliest failure counted | Check the receiver URL and its availability; the failed notification is in the ledger as `NOTIFICATION_FAILED`. |
| A9 | info (logged at WARNING) | `past_retain_until_not_erased > 0` | The earliest `retain_until` counted | Operator task: decide on erasure (item 6). |

**A failing nightly run gives two ERROR lines.** They are written by different steps and mean
different things:

1. `alert: code=LEDGER_INTEGRITY run_id=… trigger=NIGHTLY valid=… first_mismatch=… head_check=…
   head_seq=… projection_mismatches=… event_ids=… report_mismatches=… report_ids=…` on the
   `ledger_ops` logger, written **once**, by the nightly step, when the failing run is recorded
   (spec 6.1). It is the detection record: which run, what failed, and the seqs and ids
   involved, never a value. A manual run (`POST /v1/ledger/verifications`) that fails writes the
   same line in the API process's log with `trigger=MANUAL`.
2. `alert: code=A1 run_id=… valid=… first_mismatch=… head_check=… projection_mismatches=…
   report_mismatches=…` on the `ops` logger, written by the alert step because the **latest**
   run fails. It repeats once per wall-clock UTC day while that run stays the latest failing run,
   and a new failing run gives a new line. It means "the platform is still in the A1 state".

**The two lines spell values differently** (audit N-1). The LEDGER_INTEGRITY line writes
`valid=false`; the A1 line writes `valid=False`, and on a run with no hash mismatch it writes
`first_mismatch=None`. A search of the logs must match both spellings, for example
`grep -iE 'valid=false'`.

**Tamper response (Model 5 Ex-5).** (a) Stop writes: tell the team, stop ingestion and review
work, and stop the worker machine if needed. (b) Export the ledger (`GET /v1/ledger/export`) and
keep the file. (c) Compare it with `chain-heads`: run `python tools/verify_ledger.py export.json
--anchor heads.jsonl` with `heads.jsonl` from the `chain-heads` branch. (d) Preserve the database:
take a Fly Postgres backup or snapshot (item 7) before any repair, and do not reset. (e) Inform
the team with the run id, the seqs and ids from the two lines, and the anchor result.

**A1 after a shorter chain clears on the next clean run** (audit F-4). The head check compares a
run with the previous run only, and A1 judges only the latest run (spec 6.1, 7.3). So after a
run that found `head_check=REGRESSED`, the next run compares with that shorter head, finds `OK`,
and A1 is gone, although the chain is still shorter than before and nothing was repaired. A
reviewer can cause that next run at once with `POST /v1/ledger/verifications`. The external
anchor does not forget. While `reset_count` stays equal to the last head's, every later anchor
run fails with `anchor: MISMATCH`, because the export no longer matches the last head; that is
possible tampering and must be investigated, and no anchor run restarts the series by itself in
that case (item 5, Rule 3). Only a raised `reset_count` restarts the series, automatically under
item 5, Rule 4, so a reset needs no manual restart; the manual new-series run is only for
starting a first series when `heads.jsonl` has no head line.
So investigate from the log lines of the REGRESSED run, not from the current dashboard:
the `LEDGER_INTEGRITY` line (run id, `head_check=REGRESSED`, `head_seq`) and the `alert: code=A1`
line (run id, `head_check`). Runs are never deleted by the application, so `GET
/v1/ledger/verifications?limit=n` still lists the REGRESSED run and the previous run's head.

## 5. Nightly verification and anchoring

**Nightly verification.** The worker runs it once per wall-clock UTC day, from
`NIGHTLY_VERIFY_HOUR_UTC` (default 2) on; a worker that was down at that hour runs it later the
same day (decision 302). It checks the hash chain, compares the head with the previous run's
head (`REGRESSED` if the chain got shorter or the old head changed), replays the ledger against
the event, disposition and harm-field rows (projection check) and re-hashes the stored report
bytes. Results go to `ledger_verification_run`, never into the ledger. To run one by hand:
`POST /v1/ledger/verifications` with the reviewer key (201 with the run); to list runs:
`GET /v1/ledger/verifications?limit=n` (REVIEWER or VIEWER, default 10, maximum 100).

**Anchoring.** `.github/workflows/chain-head.yml` runs daily at 03:17 UTC (`17 3 * * *`, after the
nightly hour) and by hand (`workflow_dispatch`). From `vars.POD_BASE_URL` it downloads
`/healthz`, then `GET /v1/ledger/export` with `secrets.POD_VIEWER_KEY`, then `/healthz` again,
and logs `reset_count` and `version`. Then `tools/chain_head.py` decides the run against
`heads.jsonl` on the `chain-heads` branch (Phase 6 Part 1 Rules 1 to 6), and only a run that
passes appends lines and pushes them without force. A run that fails commits nothing.

- Rule 1: both `/healthz` readings must have an integer `reset_count`, and the two must be equal.
  Two different readings fail with "reset during download, run again".
- Rule 2: the last head is the last line with `seq` and `hash` and no `new_series` key. A head
  line without `reset_count` takes the `reset_count` of the nearest new-series line, or the
  `new_reset_count` of the nearest restart line, above it, or 0.
- Rule 3: when `reset_count` equals the last head's, `tools/verify_ledger.py --anchor` checks the
  export against the last head, as before: the run fails if the export does not verify, the
  chain is shorter than the last head, or the head's entry is missing or has another hash. On a
  pass one head line is appended.
- Rule 4: when `reset_count` is higher, the deployment was reset. The export must verify without
  `--anchor`, and its entry 1 must be recorded later than the last head's `taken_at`, because a
  real reset reseeds entry 1 at the real time; otherwise the run fails with "series restart
  refused: entry 1 is not newer than the last head". On a pass a restart line and then a head
  line are appended, and the run shows the warning "the anchor series restarts after N resets of
  the deployment (reset_count A to B); compare with the booked windows".
- Rule 5: when `reset_count` is lower, the run fails with "reset_count went backwards".
- Rule 6: a scheduled run never starts a series, so with no head line it fails (decision 299).
  Only a run by hand with `new_series: true` and a non-empty `reason` starts one (restart runbook
  below).

`heads.jsonl` holds three kinds of line, with their keys in this order:

| Line | Keys |
| --- | --- |
| Head | `taken_at`, `base_url`, `app_version`, `seq`, `hash`, `recorded_at`, `verify`, `reset_count` |
| Restart (Rule 4) | `series_restart`, `old_reset_count`, `new_reset_count`, `taken_at`, `run_id`, `previous_seq`, `previous_hash` |
| New series (Rule 6) | `new_series`, `reason`, `reset_count`, `previous_seq`, `previous_hash`, `actor` |

The one head line written before Phase 6, line 2 of `heads.jsonl` at `62c3991`, has no
`reset_count`, so under Rule 2 it takes 0 from the new-series line above it. A restart line
has no `seq` and no `hash`, so `tools/verify_ledger.py --anchor` skips it and reads the head line
after it. The export is never printed, uploaded or committed.

The workflow also fails before any download when `POD_BASE_URL` does not start with `https://`
(plain `http://` is accepted only for `localhost` or `127.0.0.1`, for runs by hand against a
local API) and when `POD_VIEWER_KEY` is empty. The viewer key is given to the download step only
and the write token to the final commit-and-push step only; neither checkout keeps credentials.
Each download gives up after 60 seconds (10 to connect), and the whole job after 10 minutes
(decision 312).

**The anchor is only as strong as the `chain-heads` branch** (audit S-6). Anyone who can
force-push `chain-heads` can rewrite or remove heads, and anyone who can dispatch the workflow
with `new_series: true` can start a new series after a real truncation. So `chain-heads` must be
protected against force-push and deletion, so that every `new_series` line stays in its
history, and only trusted maintainers may run the workflow by hand. The repository ruleset
`chain-head` (id 27863758, created on 22 November 2026 at 23:27 UTC, active on
`refs/heads/chain-heads`, no bypass actor) blocks deletion and force-push of `chain-heads` with
its rules `deletion` and `non_fast_forward`. Who may dispatch the workflow by hand is unknown.

The repository variable `POD_BASE_URL`, the secret `POD_VIEWER_KEY` and the branch `chain-heads`
all exist (decisions 311, 312). The run of 1 December 2026 at 21:30 UTC (run 11, id 46749580769)
downloaded the export with HTTP 200. On 10 December 2026 `chain-heads` was at `62c3991`, the
new-series run of 22 November 2026 (run 2, id 45083092748); on 12 December 2026 it was at
`adc1f55`, written by run 21 (the note of 12 December 2026 below). The workflow runs from main,
and the Phase 6 version above has run from main since the merge of 11 December 2026 (pull
request 22).

**A restart must be explained by a booked reset.** Rule 4 accepts a restart on a raised
`reset_count` alone. That counter is raised only by `POST /v1/test/reset`, which any holder of the
published test keys may call (REVIEWER or VIEWER; the console's suite runner calls it too), or by
the database owner role, since the application role may only read `platform_counter` (migration
0010, lines 116 to 118). So every restart line must be compared with the booked windows in
`docs/evidence/bookings.md`; that file does not exist yet and is created by Phase 6 Part 3. A
restart with no booked window that covers it is treated as possible tampering (item 4, tamper
response).

**The first restart.** The last head has seq 3 and, under Rule 2, `reset_count` 0. Run 11 read
`reset_count` 190 on 1 December 2026, and run 18 read `reset_count` 200 on 9 December 2026. So
the first scheduled run after the merge into main, if the deployment is still as run 18 saw it,
will append a restart line from 0 to 200 and a new head. It covers the 190 resets made between
22 November 2026 at 23:24 UTC and 23 November 2026 at 13:10 UTC, and the 10 more resets made
between run 11 and run 18. That restart passes mechanically only: who made those resets is
unknown, no booked window covers them, and they must not be reported as explained. The harness
setup call (`POST /system/test/setup`) resets the database, so tester runs and development use
are the likely sources, but nothing records who made each reset.

**Scheduled runs start late.** Runs 3 to 11 of the schedule were created between 11:58 and 21:30
UTC, 8 to 18 hours after the 03:17 UTC cron time. So a scheduled run can fall inside a booked
window, and a reset during its download fails it with "reset during download, run again". Run it
again by hand after the window; that run is an ordinary anchor run, without `new_series`.

**The first Chain head run on main** (team decision of 11 December 2026). After the merge into
main, a team member starts the first run by hand instead of waiting for the schedule: in the
repository's Actions tab, open the workflow Chain head, choose "Run workflow" on main, leave
`new_series` unticked (false) and leave `reason` empty. It must never be started with
`new_series` true: that starts a new series instead of a restart (Starting a first series by
hand, below). While it runs, nothing else may touch the deployed service: no tester setup, no
`POST /v1/test/reset`, no clock advance and no suite run, because a reset between its two
`/healthz` readings fails it.

Expected outcome: `tools/chain_head.py` reads a `reset_count` higher than the last head's 0, the
export verifies and its entry 1 is newer than the last head's `taken_at`, so the run appends a
restart line from `reset_count` 0 to the live count and then a new head line, commits
`heads.jsonl` to `chain-heads` and passes. It shows the warning "the anchor series restarts
after N resets of the deployment (reset_count 0 to N); compare with the booked windows", where
N is the live count (200 at run 18). This warning is expected on the first run because the
deployed database was reset many times after the 22 November anchor and no booked window covers
those resets. Record the run's address, the warning and the two added lines in the ANCHOR row's
evidence.

**Note of 12 December 2026: the first scheduled run on main.** Run 21 of the Chain head workflow
(id 49010509433) was a scheduled run, not the run by hand described above. It ran from main at
ff567f5, was created on 12 December 2026 at 18:31 UTC and succeeded. Read from its log through
the GitHub API: both `/healthz` readings and the export returned HTTP 200, and it logged
`reset_count=200 version=83071fc`. `tools/chain_head.py` read the last head as seq 3 with
`reset_count` 0, verified the export (`valid: true`, 3 entries checked, no first mismatch),
showed the warning "the anchor series restarts after 200 resets of the deployment (reset_count
0 to 200); compare with the booked windows" and printed "appended 2 line(s); head seq=3
reset_count=200". So it appended a restart line from `reset_count` 0 to 200 and then a head line
with seq 3 and `reset_count` 200. It committed them to `chain-heads` as adc1f55, "chain head
2026-12-12 (run 49010509433)", and pushed 62c3991..adc1f55. The log prints no hash.

If it fails, the log shows one `::error::` line from `tools/chain_head.py`:

| Message | What to do |
| --- | --- |
| `reset during download, run again (reset_count X before the export, Y after)` | Check that nothing else is using the service, then run the workflow again by hand the same way |
| `unusable /healthz reading: ... reading cannot be read`, `is not JSON`, `is not a JSON object` or `has no integer reset_count` | Send the log line to the team |
| `reset_count went backwards (last head 0, now X)` | Send the log line to the team |
| `the export does not match the last head` | Send the log line to the team |
| `the export does not verify, so the series cannot restart` | Send the log line to the team |
| `series restart refused: the export has no single entry 1` | Send the log line to the team |
| `series restart refused: entry 1 is not newer than the last head` | Send the log line to the team |
| `the heads file cannot be read`, `line N of the heads file is not valid JSON`, `line N of the heads file is not a JSON object`, `a head line in the heads file has no usable seq or hash`, `the head line at seq N has no usable reset_count` or `no head line in heads file (a new series is started by hand)` | Send the log line to the team |
| `the export cannot be read` or `the export has no entries, so there is no head to record` | Send the log line to the team |
| `--taken-at is not a UTC time ending in Z`, or the same for entry 1's `recorded_at` or the last head's `taken_at` | Send the log line to the team |

The workflow's own steps can also stop before `tools/chain_head.py` runs, with "the repository
variable POD_BASE_URL is not set", "the secret POD_VIEWER_KEY is not set" or a failed download
of `/healthz` or of the export; send that log line to the team too. On any failure nothing is
committed to `chain-heads`.

**After the first scheduled run following the merge and the redeploy,** check:

- the run is green;
- exactly one restart line and then one head line were added to `heads.jsonl`;
- the restart was compared with the booked windows in `docs/evidence/bookings.md`;
- the next run takes the equal case of Rule 3 and adds one head line only;
- `/healthz` shows the expected commit as `version` (item 2).

Status on 12 December 2026: run 21 (note above) was the first scheduled run on main. It was
green and added exactly one restart line and then one head line. It logged `version` 83071fc, a
commit of main that contains migration 0011. The comparison with the booked windows and the next
run are not recorded here yet.

**What is detected:** a changed entry anywhere (hash chain); a shorter chain or a changed entry at
or below the previous run's head (head check); truncation below, or a rewrite at or below, the
last anchored head even if every later hash was recomputed (`chain-heads`); an edited
`event.state`, `event.deadline_utc`, event metric fields, the latest disposition's tier,
deadline, anchor and calendar and the disposition count, the four harm-field statuses, and the
report rows and hashes (projection check); changed stored report bytes (report check).

**What is not detected:** entries appended after the last anchor (up to about 24 hours) can be
truncated or forged until the next anchor run, and were never anchored; `event.detected_at`,
`received_at`, `retain_until`, `evidence_bundle`, `evidence_sha256`, `harm_field.evidence` and
`confirmed_at`, and `metric_sample` rows, which no ledger payload carries (Q-7).

**Starting a first series by hand** (spec 6.2; Phase 6 Part 1 Rule 6). A test reset no longer
needs a manual restart: the next run restarts the series itself under Rule 4, and the restart is
then compared with the bookings as above. A run by hand with `new_series: true` is only for a
first series, when `heads.jsonl` has no head line and every anchor run fails with "no head line
in heads file (a new series is started by hand)". `chain-heads` has had a head line since 22
November 2026 (line 2, written at `62c3991`; on 12 December 2026 the branch was at `adc1f55`,
with a restart line and a second head line after it), so this runbook is not needed while that
file stays.

- (a) Confirm from the failed run's log that it failed because `heads.jsonl` has no head line.
  If it failed for any other reason, do not start a series.
- (b) In GitHub Actions, run `chain-head.yml` by hand (`workflow_dispatch`) with
  `new_series: true` and a `reason`. That run verifies the export without `--anchor` and appends
  a new-series line and a head line. `previous_seq` and `previous_hash` are those of the last
  head line if the heads file has one, and null otherwise.
- (c) Check that `heads.jsonl` on `chain-heads` gained the new-series line followed by a head
  line, and that the next scheduled run passes and adds one head line.

## 6. Retention and erasure

**Rule.** `retain_until = max(detected_at + 6 calendar months, detected_at + 183 days)`, set once
when the event is created; it covers the event and everything linked to it (spec 5.1). Nothing is
purged (D9).

**Finding due records.** The dashboard's `retention.past_retain_until_not_erased` and alert A9.

**Erasing.** Operator-triggered, never automatic (D8): `POST /v1/events/{event_id}/erasure`
with the reviewer key (Part 2's route, spec 4.4; not on the Part 3 branch). 409
`RETENTION_NOT_EXPIRED` before `retain_until`, 409 `ALREADY_ERASED` the second time, otherwise
200 and one `RECORD_ERASED` ledger entry that names the erased fields, never their values.
Check first that no open investigation still needs the record (no legal hold exists in the
system).

**An erased event stays where erasure found it** (re-audit N2 and N3; Part 2's routes, so as
observed by the re-audit on the merged tree, not on the Part 3 branch):

- An event that was never disposed stays FLAGGED, or UNDER_REVIEW once a reviewer has opened it,
  for good: every disposition on an erased event is refused with 409 `ALREADY_ERASED` (Part 2
  decision 287), and nothing else moves a breach event out of those states. The spec does not
  say what should happen; the dashboard's `events.by_state` keeps counting it there.
- A DISPOSITIONED serious event that is erased before its report was submitted keeps alert A7
  and then A6 (and `deadlines.passed_unsubmitted` on the dashboard) for good: the report and its
  submission answer 410 `RECORD_ERASED`, so no submission can clear them. The A6 row of spec 7.3
  does not exclude erased events, and the alert is not changed. Before erasing such an event,
  submit its report or record why it is not submitted; after erasure, treat that A6 as known.

Neither has a code change. Whether any other path (for example a later revision or a gap
closure) can still move such an event is UNVERIFIED beyond the re-audit's probe.

**Limits (spec 4.7).** Only rows written from migration 0009 on can be erased. Backups and volume
snapshots keep destroyed keys until they expire (item 7). `actor_id` is not erased. Erasure gives
erasure, not confidentiality (D7).

## 7. Backups and restore

The database is a Fly Postgres app (item 2). **The backup retention of Fly Postgres is
UNVERIFIED (Q-6)**, and so is the restore procedure: no backup or restore has been run or tested
for this project. Take a backup or volume snapshot before a deploy that migrates and before any
repair after an A1. Erasure (item 6) is permanent only once every backup that holds the
destroyed key has expired, which depends on that unverified retention.

## 8. Test environment etiquette

The deployed service runs `ENVIRONMENT=test` with published test keys, shared by everyone who
tests against it (LIM-03).

- **Book a window** with the team before any reset, clock advance or suite run, and do not run
  suites at the same time as another team. `fly.toml` keeps the API always on for the staff
  project-tester window (Wed to Thu); do not stop machines then.
- **Reset** (`POST /v1/test/reset`, REVIEWER or VIEWER) empties the data tables, reseeds, sets the
  clock offset to 0 and adds 1 to `reset_count`. The next anchor run restarts the series by
  itself (item 5, Rule 4), and that restart is trusted only if a booked window covers the reset.
- **Clock** (`POST /v1/test/clock/advance`) moves the application clock for everyone. Advance
  only what the test needs (LIM-12: not into year 9999), and reset afterwards.
- **Keys** are public test keys: never put real personal data or secrets into the service or a
  webhook URL (LIM-13, LIM-14).

**Staff and cross-team testing through `/system` and `/tester` (fix round 2).** The system test
interface allows one active session at a time. While one is active, a setup for another session
is refused with 409 (source `system`) and nothing is reset, so a tester that gets this 409 should
not retry in a loop: either finish the run that holds the session (a self-run of this
deployment's tester releases it as soon as the run ends or aborts), or wait until it has had no
activity for `SESSION_IDLE_SECONDS` (600 s by default), then set up again. A session that was set
up and abandoned blocks setups for up to that window; restarting the API also clears it. The
window is refreshed only by the session's setup, its `GET /system/test/report` reads and its own
tester run, not by project API calls, so a staff run longer than the window should read its
system report now and then, or the window should be raised for the staff testing days. Book the
window as for any other suite run: the console suite runner and `POST /v1/test/reset` are not
covered by this rule and still reset the data at any time.

## 9. Known limitations

Carried from Phase 4 (Phase 4 report Q7.2):

- LIM-05: reminders go only to registered webhooks; there is no e-mail or named compliance
  officer account.
- LIM-06: delivery is at least once and a retry can reorder reminders (intended design).
- LIM-07: a reminder already triggered is still delivered after a revision to NOT_SERIOUS, and a
  notification is routed once.
- LIM-08: no reminder fires while machines are stopped; each fires once, late, on wake. Alert A5
  shows it.
- LIM-09: a reviewer's GET of a FLAGGED breach event starts the review (agreed behaviour).
- LIM-14: the deployment is in Fly region `iad` (US East), not an EU region.
- LIM-15: working-day deadlines use UTC days.

Phase 5:

- Closure reports cannot be submitted, so a "Final (Non-reportable incident)" is filed outside
  the system (Q-14).
- Rows written before migration 0009 cannot be erased (spec 4.7).
- Erasure gives erasure, not confidentiality (D7): the data keys are stored unwrapped.
- Entries after the last anchor are not anchored (item 5), and the columns listed there are not
  covered by any check.
- A raised `reset_count` restarts the anchor series, and the restart is trusted only if it is
  compared with the booked windows (item 5).
- Report reads are views (Phase 6 Part 1 Rule 7, which reverses Phase 5 D19). Every successful
  `GET /v1/events/{event_id}/report`, JSON or PDF, and every successful
  `GET /v1/reports/{report_id}` appends one `EVENT_VIEWED` for the event and the caller; the
  first read appends it after `REPORT_ASSEMBLED`, in the same transaction. The listing
  `GET /v1/events/{event_id}/reports` appends nothing, and a refused read (400, 401, 403, 404,
  409 or 410) appends nothing. The extra append takes the ledger lock and holds it until the
  commit, so concurrent report reads serialize on that lock, and the ledger grows by one entry
  for every report read.
- A manual verification that waits longer than `LOCK_TIMEOUT` (5 s on Fly and in compose) for
  another run's verification lock returns 500 `INTERNAL_ERROR`, not a busy answer (audit F-3).
  The nightly step fails the same way, is logged by type name only (`nightly verification
  failed: type=…`; the API logged `type=OperationalError` for the same wait) and is retried on
  the next worker iteration. A normal run is short:
  the audit timed 0.09 s for 4,006 entries and saw ten concurrent manual runs all return 201
  under `LOCK_TIMEOUT=5s`, so a wait that long means another run is stuck.
- After a REGRESSED run, A1 clears on the next clean run (item 4); the anchor keeps failing.
- An erased event that was never disposed stays FLAGGED or UNDER_REVIEW, and A6 stays raised
  for an erased, unsubmitted serious event (item 6; re-audit N2, N3).

## 10. Secrets inventory

Names only, never values.

| Name | Where | Notes |
| --- | --- | --- |
| `DATABASE_URL` | Fly secret (set by `deploy-fly.sh`) | Application role. |
| `DATABASE_ADMIN_URL` | Fly secret (set by `deploy-fly.sh`) | Owner role: migrations and reset. |
| `INGEST_KEY_SYS_42`, `REVIEWER_KEY`, `VIEWER_KEY` | `fly.toml` `[env]` on main | Published test keys (LIM-03), not secrets. |
| `REVIEWER_2_KEY` | Fly secret, when Part 1 is deployed | Needs the team's approval (spec 11.6). |
| `POD_VIEWER_KEY` | GitHub Actions secret | Read by `chain-head.yml` only, through the download step's `env`. Exists: the run of 1 December 2026 (id 46749580769) downloaded the export with it. |
| `GITHUB_TOKEN` (`github.token`) | Created by GitHub for each run | `chain-head.yml` gives it to the commit-and-push step's `env` only (`contents: write`); the checkouts do not keep it. |
| `POD_BASE_URL` | GitHub Actions repository variable (not a secret) | The deployed base URL for `chain-head.yml` (decision 311). Exists: the run of 1 December 2026 (id 46749580769) downloaded from it. |

`scripts/cloud-bootstrap-db.sql` and `deploy-fly.sh` hold the database role passwords used for
the test deployment; they are not repeated here.
