# Deployment model

| | |
| --- | --- |
| Title | Deployment: the Fly app and its machines, PostgreSQL, the release step, settings and secrets, the CI and Chain head workflows, the deploy script, rollback, and who does what |
| Label | Phase 6 final |
| Date | 12 December 2026 |
| Checked against | main at `ff567f5`; checks rerun at `d517931` on 13 December 2026 |
| Purpose | Shows where each process runs and how a commit of main becomes a running release, and how it is rolled back. Replaces the Phase 5 deployment view ([deployment-phase5.mmd](deployment-phase5.mmd)), which has no Pod interface routes, no `/system/v1` prefix, no rollback and no reset-aware Chain head. Every statement below is read from `fly.toml`, `Dockerfile`, `.github/workflows`, `scripts`, `app/runtime.py`, `docs/operations.md` or the GitHub API; nothing was run against Fly or the deployed service. |

Source [phase6_deployment.mmd](phase6_deployment.mmd); images
[phase6_deployment.png](phase6_deployment.png), [phase6_deployment.svg](phase6_deployment.svg).

![Deployment](phase6_deployment.png)

**Check.** `python docs/models/consistency/check_models.py deployment` looks up every quoted text of
section 6 in the file it names ([consistency/deployment.txt](consistency/deployment.txt)).

## 1. Fly app, machines and image

| Item | Value | Source |
| --- | --- | --- |
| App | `eu-ai-act-monitor-api`, primary region `iad` | `fly.toml` |
| Processes | `api` (`python -m app.runtime api`: uvicorn on port 8000) and `worker` (`python -m app.runtime worker`) | `fly.toml` `[processes]`, `app/runtime.py` |
| Machines | one `shared-cpu-1x`, 512 MB machine per process | `fly.toml` `[[vm]]` |
| Public service | the `api` process only, internal port 8000, HTTPS forced, `auto_stop_machines = "off"`, `min_machines_running = 1` | `fly.toml` `[http_service]` |
| Fly health check | `GET /livez` every 15 s, timeout 5 s, grace 30 s. `/healthz` is not used because it is 503 when the sweeper is stale | `fly.toml` |
| Restart | `policy = "always"`, 10 retries, both processes | `fly.toml` `[[restart]]` |
| Image | `python:3.12-slim-bookworm`; copies `pyproject.toml`, `alembic.ini`, `app`, `migrations`, `tools`, `tests`, `scripts`, `pod_spec.txt`; installs `.[dev]` (pytest, for the in-service suite); runs as user `monitor` (uid 10001); `ARG GIT_SHA` becomes `ENV APP_VERSION`, which `/healthz` reports as `version` | `Dockerfile` |
| Database | a separate Fly Postgres app, default `eu-ai-act-monitor-db`, single node, `shared-cpu-1x`, 1 GB volume; database `monitor_test`; roles `monitor_owner` (owner of schema `public`) and `monitor_app` (application role) | `scripts/deploy-fly.sh`, `scripts/cloud-bootstrap-db.sql` |
| Console | static files in `app/static`, served by the API at `/ui/`; `scripts/deploy-vercel.sh` can also publish them to Vercel with `API_BASE_URL` | `app/main.py`, `scripts/deploy-vercel.sh` |

## 2. Release step and process start

`fly deploy` runs `[deploy] release_command = "prepare"` before the new machines start.
`prepare` (`app/runtime.py`) waits for PostgreSQL, runs `alembic upgrade head` with the owner
connection `DATABASE_ADMIN_URL`, then installs the seed fixtures with `seed(reset_clock=True)`:
the published keys, the monitored system and its threshold, and the simulated clock offset set
back to 0. The seed refuses to run unless `ENVIRONMENT=test`. The `api` and `worker` processes
wait until the database is at the image's head (0011 on main) and seed again without resetting
the clock. `prepare` never downgrades.

## 3. Settings and secrets

| Name | Where it is set | Kind |
| --- | --- | --- |
| `ENVIRONMENT=test`, `LOCK_TIMEOUT`, `LOG_LEVEL`, `CORS_ORIGINS=*`, `SUITE_BASE_URL`, `TESTER_TARGET_URL`, `DEADLINE_CALENDAR`, `DEADLINE_HOLIDAYS`, `ESCALATION_PERCENTAGES` | `fly.toml` `[env]` | Settings, in the repository |
| `INGEST_KEY_SYS_42`, `REVIEWER_KEY`, `VIEWER_KEY` | `fly.toml` `[env]` | Published test keys, in the repository (LIM-03); not secrets |
| `DATABASE_URL` (application role), `DATABASE_ADMIN_URL` (owner role), `SUITE_BASE_URL` | Fly secrets, set by `scripts/deploy-fly.sh` with `fly secrets set` | Secrets on Fly. The role passwords are the same fixed values as the local and CI fixtures and appear in `scripts/deploy-fly.sh` and `scripts/cloud-bootstrap-db.sql` |
| `REVIEWER_2_KEY` | Fly secret when set (`docs/operations.md` item 10) | Whether it is set on the deployment is not readable from the repository |
| `APP_VERSION` | Built in from `--build-arg GIT_SHA` | Image metadata |
| `POD_VIEWER_KEY` | GitHub Actions secret | Given only to the download step of `chain-head.yml` |
| `POD_BASE_URL` | GitHub Actions repository variable | The deployed base URL for `chain-head.yml` |
| `github.token` | Created by GitHub per run | Given only to the push step of `chain-head.yml` (`contents: write`) |

## 4. Workflows and branches

**CI (`.github/workflows/ci.yml`)** runs on every push and every pull request.

- Job `test`, against a PostgreSQL 16 service container:
  - `ruff check .`, `ruff format --check .`, `mypy`
  - `pytest --ignore=tests/acceptance`
  - On main, on the integration branches and on pull requests into main or `phase6-integration`, it also runs:
    - `pytest --run-integration`
    - the gate `tools/check_acceptance.py`, which requires all 18 acceptance criteria to pass
- Job `image` builds the compose stack (`docker compose up -d --build --wait`) and checks `/healthz`. Under the same branch condition it also runs:
  - the HTTP acceptance runner (`tests/acceptance`, with a sink, where no test may skip)
  - `tools/run_model5.py`
  - the Phase 4 and Phase 5 demos

**Chain head (`.github/workflows/chain-head.yml`).** It runs on the cron `17 3 * * *` (03:17 UTC daily) or by hand with `new_series` and `reason`. In order:

1. Reads `GET /healthz`.
2. Downloads `GET /v1/ledger/export` with the viewer key.
3. Reads `/healthz` again.
4. `tools/chain_head.py` decides the run (reset-aware rules of `docs/phase6/part1_decisions.md`) and runs `tools/verify_ledger.py`.
5. Only on a pass, it appends to `heads.jsonl` on the branch `chain-heads` and pushes without force.

The export never leaves the runner's temporary directory.

**Branches.**

- The branch `chain-heads` is protected by the active repository ruleset "chain-head", which has the rules `deletion` and `non_fast_forward` and no bypass actors (GitHub API, 12 December 2026).
- `main` has no branch protection and no ruleset (`protected: false`, rules for main `[]`, same reading).

## 5. Deploy, rollback and who does what

**Deploy.** `scripts/deploy-fly.sh` does a first deploy. It:

1. Refuses a dirty working tree.
2. Creates the app and the Postgres app if they are missing, and attaches the database.
3. Runs `scripts/cloud-bootstrap-db.sql`.
4. Sets the three secrets.
5. Runs `fly deploy -a "$APP" --ha=false --build-arg GIT_SHA="$GIT_SHA"`, with the first seven characters of HEAD.

A later redeploy uses only that `fly deploy` command, run from a clean checkout of main (`docs/operations.md` item 2).

**Rollback after 0011** (`docs/operations.md` item 2). An image without the 0011 file cannot start on a database at 0011. So a rollback takes two steps, in this order:

1. On a machine of the current release, downgrade the database to 0010 with the same Alembic call that `prepare` makes.
2. Deploy the previous commit with the direct command.

The downgrade only grants DELETE back on the twelve tables and changes no data. After the rollback, report reads append nothing again. A rollback to 767d657 also removes the Pod interface routes and the `/system/v1` prefix.

**Deployed version.** This is a dated reading, not a live check: the deployed service was not called. On 12 December 2026 the last head line on `chain-heads` (commit `adc1f55`, Chain head run 49010509433, scheduled, success, 18:32 UTC) recorded `app_version` `83071fc` and `reset_count` 200, after a restart line (reset count 0 to 200). `83071fc` is an ancestor of main. `git diff --stat 83071fc ff567f5` lists only:

- `docs/install_and_demo.md`
- `docs/operations.md`
- `docs/phase6/part1_decisions.md`
- `docs/tester_access.md`

So at ff567f5 main differed from the recorded deployed build only in documents. Since then two
files that the image copies (`Dockerfile`: `COPY tests ./tests`, `COPY tools ./tools`) have
changed on main: `tests/phase6/test_documents.py` (pull request 26) and `tools/m7_grants.sql`
(pull request "Phase 6: Documentation sync"). The service neither imports nor runs either one:
the in-service suite runs only `tests/acceptance` (`app/suite_runner.py`), and
`tools/m7_grants.sql` is run by hand for check M7. So `git diff --stat 83071fc origin/main` now
shows documents plus those two files, and the service built from main behaves as the one built
from `83071fc`.

**Who does what.**

| Role | Who | Evidence |
| --- | --- | --- |
| Deploys, and holds the owner connection for M7 and a rollback | Bhanu Adaveni | `docs/operations.md` item 2; `docs/phase6/pod_interface_decisions.md` |
| Starts a Chain head series by hand (`new_series`) | Shadiamw, for the first series | the `actor` of the new-series line in `heads.jsonl` |
| Runs the nightly anchor | GitHub Actions on schedule; commits as `github-actions[bot]` | `chain-head.yml` |
| Merges into main | Anyone with write access: main has no protection | GitHub API |

The repository does not record who may dispatch the Chain head workflow besides the series starter, and it does not record whether `REVIEWER_2_KEY` is set on Fly.

## 6. Facts checked

Each quoted text is looked up, with whitespace squashed, in the file named.

| Claim | File | Quoted text |
| --- | --- | --- |
| App and region | `fly.toml` | `app = "eu-ai-act-monitor-api"` `primary_region = "iad"` |
| Two processes | `fly.toml` | `api = "api"` `worker = "worker"` |
| Release step | `fly.toml` | `release_command = "prepare"` |
| Public service on the api process | `fly.toml` | `internal_port = 8000` `force_https = true` `auto_stop_machines = "off"` `min_machines_running = 1` `processes = ["api"]` |
| Health check on /livez | `fly.toml` | `interval = "15s"` `path = "/livez"` |
| Restart policy | `fly.toml` | `policy = "always"` `retries = 10` |
| Machine size | `fly.toml` | `size = "shared-cpu-1x"` `memory = "512mb"` |
| Test mode and published keys | `fly.toml` | `ENVIRONMENT = "test"` `INGEST_KEY_SYS_42 =` `REVIEWER_KEY =` `VIEWER_KEY =` |
| Base image, user and version | `Dockerfile` | `FROM python:3.12-slim-bookworm` `useradd --create-home --uid 10001 monitor` `ARG GIT_SHA` `ENV APP_VERSION=$GIT_SHA` `USER monitor` |
| Image contents | `Dockerfile` | `COPY app ./app` `COPY migrations ./migrations` `COPY tools ./tools` `COPY tests ./tests` `COPY scripts ./scripts` `COPY pod_spec.txt ./pod_spec.txt` `RUN pip install --no-cache-dir ".[dev]"` |
| Entrypoint | `Dockerfile` | `ENTRYPOINT ["python", "-m", "app.runtime"]` |
| prepare migrates and seeds | `app/runtime.py` | `def prepare() -> None: wait_for_database() command.upgrade(_alembic_config(), "head") seed(reset_clock=True)` |
| Seed only in test mode | `app/runtime.py` | `raise RuntimeError("container seed requires ENVIRONMENT=test")` |
| Deploy script refuses a dirty tree | `scripts/deploy-fly.sh` | `STATUS="$(git status --porcelain)"` `GIT_SHA="$(git rev-parse HEAD \| cut -c1-7)"` |
| Deploy script sets the secrets | `scripts/deploy-fly.sh` | `fly secrets set -a "$APP"` `DATABASE_URL=` `DATABASE_ADMIN_URL=` `SUITE_BASE_URL=` |
| Deploy command | `scripts/deploy-fly.sh` | `fly deploy -a "$APP" --ha=false --build-arg GIT_SHA="$GIT_SHA"` |
| Postgres app default | `scripts/deploy-fly.sh` | `PG_APP="${FLY_POSTGRES_APP:-eu-ai-act-monitor-db}"` |
| CI triggers | `.github/workflows/ci.yml` | `on: push: pull_request:` |
| CI static checks and tests | `.github/workflows/ci.yml` | `run: ruff check . && ruff format --check . && mypy` `run: pytest --ignore=tests/acceptance --junitxml=test-results.xml` `run: pytest --run-integration --ignore=tests/acceptance` `run: python tools/check_acceptance.py test-results-integration.xml` |
| CI image job | `.github/workflows/ci.yml` | `run: docker compose up -d --build --wait` `run: python tools/run_model5.py` `run: python tools/demo_phase4.py` `run: python tools/demo_phase5.py` |
| Chain head schedule and inputs | `.github/workflows/chain-head.yml` | `- cron: "17 3 * * *"` `workflow_dispatch:` `new_series:` `reason:` |
| Chain head secrets per step | `.github/workflows/chain-head.yml` | `VIEWER_KEY: ${{ secrets.POD_VIEWER_KEY }}` `PUSH_TOKEN: ${{ github.token }}` `persist-credentials: false` |
| Chain head decides and pushes | `.github/workflows/chain-head.yml` | `python main/tools/chain_head.py` `push origin HEAD:chain-heads` |
| Rollback is two steps | `docs/operations.md` | `So a rollback is two steps, in this order:` `Downgrade the deployed database to 0010 first, while the current release still runs.` `Deploy the previous image:` |
| Deployer | `docs/operations.md` | `The deployer is Bhanu Adaveni.` |
