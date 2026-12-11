# Install and demonstration guide

From a fresh clone to a running stack and the demonstration scripts. Every command below was run
by the Part 4 agent in a fresh clone of this branch on Windows 11, on 6 December 2026 (03:24 to
03:35 UTC on 7 December), with Docker Desktop 29.5 and Python 3.12. The output under each
command is the real output, shortened where it is long. A command that was not run is marked
**Not run** and is for a person to run.

On Linux or macOS, write `.venv/bin/python` where this guide writes `.venv/Scripts/python.exe`.
The keys in these commands are the published local test keys of `docker-compose.yml`. They are
not secrets and must not be used for anything but a local stack (LIM-03).

You need Git, Python 3.12 (the project requires 3.12 and no other), and Docker with Compose.

## 1. Clone

```sh
git clone https://github.com/Shadiamw/EU_AI_ACT_MONITOR.git
cd EU_AI_ACT_MONITOR
git switch main
```

**Not run.** The run used a clone of the local repository, not of GitHub.

## 2. Python environment

```sh
python -m venv .venv
.venv/Scripts/python.exe -m pip install -e ".[dev]"
```

**Output (run 6 December 2026):** the first command printed nothing and exited 0. The second
ended with `Successfully installed Mako-1.4.3 ... alembic-1.20.1 ...` and exit 0. It took about
two and a half minutes.

## 3. Start the stack

```sh
docker compose up -d --build --wait
```

**Output (run 6 December 2026):** the build took 2 minutes 38 seconds. It ended with

```text
 Container fresh-migrate-1 Exited
 Container fresh-postgres-1 Healthy
 Container fresh-sink-1 Healthy
 Container fresh-worker-1 Healthy
 Container fresh-api-1 Healthy
```

and exit 0. The stack is PostgreSQL 16, a migration job, the API on port 8000, the worker and
the webhook sink on port 8765.

## 4. Check it is up

```sh
curl --fail --silent --show-error http://127.0.0.1:8000/healthz
```

**Output (run 6 December 2026):**

```text
{"sweeper_last_ran_seconds_ago":3,"pending_deliveries":0,"oldest_pending_delivery_seconds":null,"overdue_escalations":0,"version":null,"last_verification":{"finished_at":"...","valid":true,...}, ...}
```

`version` is `null` because this build was not given `--build-arg GIT_SHA`. A deployment passes
the commit (`docs/operations.md`, item 2).

The console is at <http://127.0.0.1:8000/ui/>. **Not run:** the console was not opened by this
agent in this run.

## 5. The Phase 4 demonstration

```sh
BASE_URL=http://127.0.0.1:8000 \
WEBHOOK_SINK_URL=http://sink:8765/hook/demo \
WEBHOOK_SINK_READ_URL=http://127.0.0.1:8765/hook/demo \
.venv/Scripts/python.exe tools/demo_phase4.py
```

**Output (run 6 December 2026), exit 0:**

```text
step 1 ok: reset: 204, no body; ledger verifies with 1 entry
step 2 ok: webhooks: 201 wh-... (flag + reminder), 201 wh-... (reminder)
step 3 ok: flag: 201 evt-...; one flag_notification received and recorded
step 4 ok: viewer detail: FLAGGED; rights pre-filled, three null, all PREFILLED_PENDING_CONFIRMATION; no disposition
step 5 ok: reviewer opens: UNDER_REVIEW
step 6 ok: viewer denied: 403 FORBIDDEN_ROLE; still UNDER_REVIEW; no new ledger entry
step 7 ok: assign OTHER_SERIOUS after 4 h: 200 DISPOSITIONED; deadline = assigned_at + 15 d; risk gap 4:00:03.303964
step 8 ok: revise to DEATH after 3 days: 200; deadline = original assigned_at + 10 d; one revision OTHER_SERIOUS -> DEATH by rev-1
step 9 ok: reminders: exactly 50, 80, 100 at their steps; none at 49, 79, 99 or after
step 10 ok: audit and verify: trail complete; server and offline verifiers valid (28 entries)
demo ok
```

## 6. The Phase 5 demonstration (the AC-16 trace)

```sh
BASE_URL=http://127.0.0.1:8000 \
REVIEWER_2_KEY=test-reviewer-key-rev-2-3e8b1f6a9c2d4705 \
WEBHOOK_SINK_URL=http://sink:8765/hook/ac16 \
WEBHOOK_SINK_READ_URL=http://127.0.0.1:8765/hook/ac16 \
.venv/Scripts/python.exe tools/demo_phase5.py
```

**Output (run 6 December 2026), exit 0.** Path S, a serious incident, from breach to
submission, was nine steps S1 to S9, each `ok`. S6 printed `200; DEATH by rev-2; deadline =
first assigned_at + 10 d`, and S9 ended `SUBMITTED; trail complete; server and offline
verifiers valid (26 entries)`. Path N, a not-serious incident, was N0 to N7, each `ok`. N4
printed `200 CLOSED, deadline_utc null; 16 days later no reminder`, N6 printed `409
NOT_SUBMITTABLE` for the closure report, and N7 ended `valid (21 entries)`. The last line was
`demo ok`.

## 7. The Compose walkthrough script

```sh
RECEIVER_PORT=8766 bash tools/demo_showcase.sh
```

The script starts its own webhook receiver. It defaults to port 8765, which the Compose sink
already uses, so this run set `RECEIVER_PORT=8766`. It needs `python3` and `curl` on the path.

**Output (run 6 December 2026), exit 0:** it printed `health`, `reset` (HTTP 204) and `verify
after seed` (`{"valid":true,"entries_checked":1,...}`); registered a webhook; ingested a drift
sample of 0.34 and received a `flag_notification`; advanced the clock 900 seconds and listed
the `monitoring_gap` event; and ended with `ledger verify` `{"valid":true,"entries_checked":9,
"first_mismatch":null}` and `demo ok`.

## 8. The HTTP acceptance runner

```sh
REVIEWER_2_KEY=test-reviewer-key-rev-2-3e8b1f6a9c2d4705 \
WEBHOOK_SINK_URL=http://sink:8765/hook/ci \
WEBHOOK_SINK_READ_URL=http://127.0.0.1:8765/hook/ci \
BASE_URL=http://127.0.0.1:8000 \
.venv/Scripts/python.exe -m pytest tests/acceptance --confcutdir=tests/acceptance -p no:cacheprovider -q
```

**Output (run 6 December 2026):** `185 passed in 298.75s (0:04:58)`, exit 0. The runner resets
the stack before each test; run it only against a local stack.

Note of 11 December 2026: the reading above is dated 6 December 2026. At the tip of
`phase6-integration` the HTTP acceptance runner gives 195 passed and 0 skipped.

## 9. The in-process tests and the checks

```sh
docker compose up -d --wait postgres
.venv/Scripts/ruff.exe check . && .venv/Scripts/ruff.exe format --check . && .venv/Scripts/mypy.exe
.venv/Scripts/python.exe -m pytest --ignore=tests/acceptance
```

**Not run in the fresh clone.** The in-process suite needs the roles of
`tests/sql/bootstrap_roles.sql` in a PostgreSQL on port 5432, or `DATABASE_URL` and
`DATABASE_ADMIN_URL` set to the Compose database on port 5433. It rebuilds the database it is
pointed at, so never point it at a stack you want to keep. The branch this guide describes was
checked this way on its own checkout: see the pull request.

## 10. Stop and clean up

```sh
docker compose down -v
```

**Output (run 6 December 2026):** the containers, the network and the `pgdata` volume were
removed, exit 0.

## What this guide does not cover

- Deploying to Fly. That needs the Fly account and is the deployer's step (`docs/operations.md`,
  items 1 to 3). **Not run.**
- The manual checks M1 to M7 (`docs/manual_checks_phase5.md`) and the evidence run
  (`tools/evidence_run.py`), which reset the deployed service and need a booked window.
  **Not run.**
