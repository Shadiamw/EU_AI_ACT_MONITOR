"""Phase 6 Part 3 stage 1: the evidence runner, the erasure helper, M7 grants, and the
results-table and step-list pins.

The runner tests use a stub /healthz server. They never call the deployed host, never
reset a stack, and never print a key.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
from collections.abc import Iterator
from datetime import UTC, date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import pytest
from sqlalchemy import Engine, text

from tests.api.conftest import ApiClient
from tests.db_helpers import bearer
from tests.records.conftest import erase, flag
from tests.reports.conftest import client as client
from tests.reports.conftest import fake_clock as fake_clock
from tests.reports.conftest import seeded as seeded
from tests.worker.conftest import FakeClock
from tools import check_erasure_chain, evidence_run

ROOT = Path(__file__).resolve().parents[2]
MANUAL = ROOT / "docs" / "manual_checks_phase5.md"
GRANTS = ROOT / "tools" / "m7_grants.sql"
PROBE_KEYS = {
    "INGEST_KEY": "probe-ingest-key-not-for-deployment",
    "REVIEWER_KEY": "probe-reviewer-key-not-for-deployment",
    "REVIEWER_2_KEY": "probe-reviewer2-key-not-for-deployment",
    "VIEWER_KEY": "probe-viewer-key-not-for-deployment",
}
PUBLIC_RECEIVER = "https://receiver.example.test/hook/evidence"
TABLES = (
    "ledger_entry",
    "disposition",
    "report",
    "report_submission",
    "ledger_verification_run",
)
MUTABLE_TABLES = (
    "api_key",
    "breach_series",
    "escalation",
    "event",
    "harm_field",
    "metric_sample",
    "monitored_system",
    "notification",
    "notification_delivery",
    "sweeper_heartbeat",
    "threshold_version",
    "webhook",
)


class _Healthz(BaseHTTPRequestHandler):
    version: str | None = "abc1234"

    def do_GET(self) -> None:  # noqa: N802
        if self.path != "/healthz":
            self.send_error(404)
            return
        body = json.dumps({"version": self.version, "reset_count": 0}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return


@pytest.fixture
def healthz() -> Iterator[str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Healthz)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    hostname = host.decode() if isinstance(host, bytes) else str(host)
    try:
        yield f"http://{hostname}:{port}"
    finally:
        server.shutdown()
        thread.join(timeout=5)


def _args(base: str, evidence: Path, **extra: str) -> list[str]:
    argv = [
        "--booked-window",
        "--base-url",
        base,
        "--expected-version",
        extra.get("version", "abc1234"),
        "--receiver-url",
        extra.get("receiver", PUBLIC_RECEIVER),
        "--evidence-root",
        str(evidence),
    ]
    if extra.get("no_flag") == "1":
        argv = argv[1:]
    return argv


def _env(**changes: str | None) -> dict[str, str]:
    env = dict(PROBE_KEYS)
    for key, value in changes.items():
        if value is None:
            env.pop(key, None)
        else:
            env[key] = value
    return env


def _refuse(
    argv: list[str],
    env: dict[str, str],
    capsys: pytest.CaptureFixture[str],
) -> str:
    with pytest.raises(evidence_run.Refused) as caught:
        evidence_run.run(argv, environ=env, out=lambda _line: None)
    message = str(caught.value)
    printed = capsys.readouterr()
    blob = message + printed.out + printed.err
    for value in PROBE_KEYS.values():
        assert value not in blob
    return message


def test_runner_refuses_without_the_flag(
    healthz: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    message = _refuse(_args(healthz, tmp_path, no_flag="1"), _env(), capsys)
    assert "booked-window" in message


def test_runner_refuses_a_null_version(
    healthz: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    _Healthz.version = None
    try:
        message = _refuse(_args(healthz, tmp_path), _env(), capsys)
    finally:
        _Healthz.version = "abc1234"
    assert "null version" in message


def test_runner_refuses_a_wrong_version(
    healthz: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    message = _refuse(_args(healthz, tmp_path, version="fffffff"), _env(), capsys)
    assert "other than the one given" in message
    assert "reports version abc1234" in message
    assert "expected fffffff" in message


@pytest.mark.parametrize(
    "receiver",
    ["http://localhost:8765/hook/x", "http://127.0.0.1:8765/hook/x", ""],
)
def test_runner_refuses_a_local_or_missing_receiver(
    healthz: str,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    receiver: str,
) -> None:
    argv = _args(healthz, tmp_path)
    if receiver:
        argv[argv.index("--receiver-url") + 1] = receiver
    else:
        argv[argv.index("--receiver-url") + 1] = ""
    message = _refuse(argv, _env(), capsys)
    assert "receiver" in message


@pytest.mark.parametrize("missing", list(PROBE_KEYS))
def test_runner_refuses_a_missing_key(
    healthz: str,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    missing: str,
) -> None:
    message = _refuse(_args(healthz, tmp_path), _env(**{missing: None}), capsys)
    assert missing in message


def _fake_runner(demo_text: str, skipped: int = 0, fail_demo: bool = False) -> Any:
    def runner(cmd: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        joined = " ".join(cmd)
        if "demo_phase5.py" in joined:
            return subprocess.CompletedProcess(cmd, 1 if fail_demo else 0, demo_text, "")
        junit = Path(str(kwargs.get("cwd", ".")))
        xml_arg = next(part for part in cmd if part.startswith("--junitxml="))
        path = Path(xml_arg.split("=", 1)[1])
        if not path.is_absolute():
            path = junit / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f'<testsuite name="pytest" tests="2" failures="0" errors="0" skipped="{skipped}"/>',
            encoding="utf-8",
        )
        stdout = "2 passed\n" + PROBE_KEYS["REVIEWER_KEY"]
        return subprocess.CompletedProcess(cmd, 0, stdout, "")

    return runner


def test_a_key_in_the_environment_never_appears_in_a_saved_file(
    healthz: str, tmp_path: Path
) -> None:
    started = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)
    code = evidence_run.run(
        _args(healthz, tmp_path),
        environ=_env(),
        runner=_fake_runner("S6 ok: DEATH by rev-2\n" + PROBE_KEYS["INGEST_KEY"]),
        now=lambda: started,
        out=lambda _line: None,
    )
    assert code == 0
    folder = tmp_path / "2026-12-06-abc1234"
    files = list(folder.iterdir())
    assert files
    for path in files:
        text = path.read_text(encoding="utf-8")
        for value in PROBE_KEYS.values():
            assert value not in text, path.name


def test_the_runner_writes_performed_by_with_the_utc_date_version_and_command(
    healthz: str, tmp_path: Path
) -> None:
    argv = _args(healthz, tmp_path)
    code = evidence_run.run(
        argv,
        environ=_env(),
        runner=_fake_runner("S6 ok: DEATH by rev-2\n"),
        now=lambda: datetime(2026, 12, 6, 23, 30, tzinfo=UTC),
        out=lambda _line: None,
    )
    assert code == 0
    text = (tmp_path / "2026-12-06-abc1234" / "performed-by.md").read_text(encoding="utf-8")
    assert "performed by an AI agent, not by a person" in text
    assert "Date, UTC: 2026-12-06" in text
    assert "Service version reported by /healthz: abc1234" in text
    assert "python tools/evidence_run.py --booked-window --base-url" in text
    assert "--expected-version abc1234" in text
    for value in PROBE_KEYS.values():
        assert value not in text


def test_performed_by_is_written_even_when_the_run_fails(healthz: str, tmp_path: Path) -> None:
    code = evidence_run.run(
        _args(healthz, tmp_path),
        environ=_env(),
        runner=_fake_runner("S6 ok: DEATH by rev-2\n", fail_demo=True),
        now=lambda: datetime(2026, 12, 6, 12, 0, tzinfo=UTC),
        out=lambda _line: None,
    )
    assert code == 1
    assert (tmp_path / "2026-12-06-abc1234" / "performed-by.md").is_file()


def test_demo_output_without_rev2_fails_rule_3(healthz: str, tmp_path: Path) -> None:
    lines: list[str] = []
    code = evidence_run.run(
        _args(healthz, tmp_path),
        environ=_env(),
        runner=_fake_runner("S6 ok: DEATH by rev-1\n"),
        now=lambda: datetime(2026, 12, 6, 12, 0, tzinfo=UTC),
        out=lines.append,
    )
    assert code == 1
    assert any("DEATH by rev-2" in line for line in lines)


def test_skipped_acceptance_tests_fail_the_run(healthz: str, tmp_path: Path) -> None:
    code = evidence_run.run(
        _args(healthz, tmp_path),
        environ=_env(),
        runner=_fake_runner("DEATH by rev-2\n", skipped=1),
        now=lambda: datetime(2026, 12, 6, 12, 0, tzinfo=UTC),
        out=lambda _line: None,
    )
    assert code == 1


def test_the_runner_prints_the_reset_warning_before_it_starts(healthz: str, tmp_path: Path) -> None:
    lines: list[str] = []
    evidence_run.run(
        _args(healthz, tmp_path),
        environ=_env(),
        runner=_fake_runner("DEATH by rev-2\n"),
        now=lambda: datetime(2026, 12, 6, 12, 0, tzinfo=UTC),
        out=lines.append,
    )
    assert lines[0] == evidence_run.RESET_WARNING
    assert "190" in lines[0] and "clock" in lines[0]


def _export(client: ApiClient) -> list[dict[str, Any]]:
    response = client.get("/v1/ledger/export", headers=bearer("viewer-1"))
    assert response.status_code == 200
    entries: list[dict[str, Any]] = response.json()
    return entries


def test_erasure_helper_passes_on_a_real_before_and_after_pair(
    client: ApiClient, fake_clock: FakeClock, tmp_path: Path
) -> None:
    event_id = flag(client)
    view = client.get(f"/v1/events/{event_id}", headers=bearer("rev-1"))
    assert view.status_code == 200
    fake_clock.advance(3600)
    harm = {
        "health_safety_harm": {"status": "NOT_APPLICABLE", "evidence": None},
        "critical_infrastructure_disruption": {"status": "NOT_APPLICABLE", "evidence": None},
        "fundamental_rights_infringement": {
            "status": "CONFIRMED",
            "evidence": "Applicant Jane Example was refused a loan",
        },
        "property_environmental_damage": {"status": "NOT_APPLICABLE", "evidence": None},
    }
    disposed = client.request(
        "POST",
        f"/v1/events/{event_id}/disposition",
        headers=bearer("rev-1"),
        json={
            "tier": "OTHER_SERIOUS",
            "rationale": "Raised by Jane Example's complaint",
            "harm_fields": harm,
        },
    )
    assert disposed.status_code == 200, disposed.text
    # retain_until is the later of six calendar months and 183 days (app/formats.py).
    fake_clock.advance(186 * 24 * 3600)
    before = tmp_path / "before.json"
    after = tmp_path / "after.json"
    before.write_text(json.dumps(_export(client)), encoding="utf-8")
    erased = erase(client, event_id)
    assert erased.status_code == 200, erased.text
    after.write_text(json.dumps(_export(client)), encoding="utf-8")
    out = tmp_path / "chain.txt"
    ok, lines = check_erasure_chain.check(before, after, event_id)
    assert ok, lines
    assert lines[-1] == "pass"
    run = subprocess.run(
        [
            sys.executable,
            str(ROOT / "tools" / "check_erasure_chain.py"),
            str(before),
            str(after),
            "--event-id",
            event_id,
            "--out",
            str(out),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0
    assert out.read_text(encoding="utf-8").endswith("pass\n")


def test_erasure_helper_fails_when_an_earlier_entry_was_changed(
    client: ApiClient, fake_clock: FakeClock, tmp_path: Path
) -> None:
    event_id = flag(client)
    before_entries = _export(client)
    tampered = json.loads(json.dumps(before_entries))
    tampered[0]["actor_id"] = "intruder"
    before = tmp_path / "before.json"
    after = tmp_path / "after.json"
    before.write_text(json.dumps(tampered), encoding="utf-8")
    after.write_text(json.dumps(before_entries), encoding="utf-8")
    ok, lines = check_erasure_chain.check(before, after, event_id)
    assert not ok
    assert lines[-1] == "fail"


def _psql_url(sqlalchemy_url: str) -> str:
    return sqlalchemy_url.replace("postgresql+psycopg://", "postgresql://", 1)


def _run_grants(app_url: str) -> str:
    env = os.environ.copy()
    env["PGPASSWORD"] = ""
    run = subprocess.run(
        ["psql", _psql_url(app_url), "-v", "ON_ERROR_STOP=1", "-f", str(GRANTS)],
        check=False,
        capture_output=True,
        text=True,
        env=env,
    )
    assert run.returncode == 0, run.stderr
    return run.stdout


def test_m7_grants_show_insert_select_and_one_blocking_trigger(
    migrated_db: None, app_engine: Engine, owner_engine: Engine
) -> None:
    output = _run_grants(os.environ["DATABASE_URL"])
    for table in TABLES:
        privileges = {
            line.split("|")[1].strip()
            for line in output.splitlines()
            if line.strip().startswith(table)
        }
        # The privilege query prints table_name | privilege_type.
        got = {
            match.group(1)
            for match in re.finditer(rf"^\s*{table}\s+\|\s+(\w+)\s*$", output, re.MULTILINE)
        }
        assert got == {"INSERT", "SELECT"}, (table, got, privileges)
        triggers = [
            line
            for line in output.splitlines()
            if line.split("|")[0].strip() == table and "BEFORE DELETE OR UPDATE" in line
        ]
        assert len(triggers) == 1, (table, triggers)
    # Migration 0011: SELECT, INSERT and UPDATE on each mutable table, and no DELETE.
    for table in MUTABLE_TABLES:
        got = {
            match.group(1)
            for match in re.finditer(rf"^\s*{table}\s+\|\s+(\w+)\s*$", output, re.MULTILINE)
        }
        assert got == {"INSERT", "SELECT", "UPDATE"}, (table, got)

    with owner_engine.begin() as conn:
        conn.execute(text("GRANT UPDATE ON TABLE ledger_entry TO monitor_app"))
    try:
        granted = _run_grants(os.environ["DATABASE_URL"])
        update_rows = re.findall(r"^\s*ledger_entry\s+\|\s+UPDATE\s*$", granted, re.MULTILINE)
        assert update_rows, granted
    finally:
        with owner_engine.begin() as conn:
            conn.execute(text("REVOKE UPDATE ON TABLE ledger_entry FROM monitor_app"))


RESULT_ROWS = (
    ("AC-02", "M1"),
    ("AC-09", "M2, the AC-09 half"),
    ("M2 panels", "M2, the panel half"),
    ("AC-13", "M3"),
    ("AC-07", "M4"),
    ("AC-18", "M5"),
    ("AC-16", "M6"),
    ("AC-06", "M7"),
    ("REQ-06", "ANCHOR"),
    ("REQ-14", "DEPLOY"),
    ("REQ-16", "BACKUP"),
    ("REQ-12", "ARTICLES"),
)


def _row_problems(cells: list[str], root: Path) -> list[str]:
    """Why a results row is neither empty nor fully recorded; no problems means it is one of them.

    Empty: the Person, Date, Service version, Evidence file and Result cells are all empty.
    Fully recorded: Person is "AI agent" or a person's name, Date is a hyphenated
    year-month-day date, the version is the 7-character commit, the evidence file names a
    file that exists, given from the repository root, and Result is pass or fail.
    """
    person, day, version, evidence, result = cells[2:]
    if not any(cells[2:]):
        return []
    problems: list[str] = []
    if not person or not any(ch.isalpha() for ch in person):
        problems.append("Person is not AI agent or a name")
    elif person.lower() == "ai agent" and person != "AI agent":
        problems.append("Person must be written exactly AI agent")
    try:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
            raise ValueError(day)
        date.fromisoformat(day)
    except ValueError:
        problems.append("Date is not a hyphenated year-month-day date")
    if not re.fullmatch(r"[0-9a-f]{7}", version):
        problems.append("Service version is not a 7-character commit")
    path = evidence.strip("`")
    if not path or not (root / path).is_file():
        problems.append("Evidence file does not name a file that exists")
    if result not in ("pass", "fail"):
        problems.append("Result is not pass or fail")
    return problems


def _check_results_table(text: str, root: Path) -> None:
    assert "## Results" in text
    start = text.index("## Results")
    rows = [
        line
        for line in text[start:].splitlines()
        if line.startswith("| ") and not line.startswith("| Criterion") and "---" not in line
    ]
    assert len(rows) == 12
    names = []
    for row in rows:
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        assert len(cells) == 7, row
        names.append((cells[0], cells[1]))
        assert _row_problems(cells, root) == [], row
    assert tuple(names) == RESULT_ROWS


def test_results_table_rows_are_empty_or_fully_recorded() -> None:
    _check_results_table(MANUAL.read_text(encoding="utf-8"), ROOT)


EVIDENCE = "docs/evidence/2026-12-10-abc1234/m3/m3-u1-u8.md"


def _table_copy_with_ac13(tmp_path: Path, cells: str) -> str:
    """A temporary copy of the results table: every row empty except AC-13 M3, set to cells.

    The copy starts from the real table's text, so it keeps working after stage 2 fills the
    real rows, and the evidence file is created under tmp_path, never under docs/.
    """
    text = MANUAL.read_text(encoding="utf-8")
    lines = []
    for line in text[text.index("## Results") :].splitlines():
        if line.startswith("| ") and not line.startswith("| Criterion") and "---" not in line:
            criterion, check = (cell.strip() for cell in line.strip("|").split("|")[:2])
            filled = cells if (criterion, check) == ("AC-13", "M3") else " | | | |"
            line = f"| {criterion} | {check} | {filled} |"
        lines.append(line)
    evidence = tmp_path / EVIDENCE
    evidence.parent.mkdir(parents=True)
    evidence.write_text("performed by an AI agent\n", encoding="utf-8")
    copy = tmp_path / "manual_checks_copy.md"
    copy.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return copy.read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "cells",
    [
        pytest.param("AI agent | | | |", id="person-only"),
        pytest.param(f" | 2026-12-10 | abc1234 | {EVIDENCE} | pass", id="no-person"),
        pytest.param(f"AI agent | | abc1234 | {EVIDENCE} | pass", id="no-date"),
        pytest.param(f"AI agent | 2026-12-10 | | {EVIDENCE} | pass", id="no-version"),
        pytest.param("AI agent | 2026-12-10 | abc1234 | | pass", id="no-evidence"),
        pytest.param(f"AI agent | 2026-12-10 | abc1234 | {EVIDENCE} | ", id="no-result"),
        pytest.param(
            "AI agent | 2026-12-10 | abc1234 | docs/evidence/missing.md | pass",
            id="evidence-file-missing",
        ),
        pytest.param(
            f"AI agent | 10/12/2026 | abc1234 | {EVIDENCE} | pass", id="date-not-hyphenated"
        ),
        pytest.param(f"AI agent | 2026-12-10 | abc12345 | {EVIDENCE} | pass", id="version-not-7"),
        pytest.param(
            f"AI agent | 2026-12-10 | abc1234 | {EVIDENCE} | passed", id="result-not-pass-or-fail"
        ),
    ],
)
def test_a_partly_filled_results_row_fails(tmp_path: Path, cells: str) -> None:
    text = _table_copy_with_ac13(tmp_path, cells)
    with pytest.raises(AssertionError, match=r"\| AC-13 \| M3 \|"):
        _check_results_table(text, tmp_path)


@pytest.mark.parametrize(
    "cells",
    [
        pytest.param(f"AI agent | 2026-12-10 | abc1234 | `{EVIDENCE}` | pass", id="ai-agent-pass"),
        pytest.param(
            f"Robin Example | 2026-12-10 | abc1234 | {EVIDENCE} | fail", id="named-person-fail"
        ),
    ],
)
def test_a_fully_recorded_results_row_passes(tmp_path: Path, cells: str) -> None:
    text = _table_copy_with_ac13(tmp_path, cells)
    _check_results_table(text, tmp_path)


def test_manual_check_step_lists_name_the_performer_and_the_evidence() -> None:
    text = MANUAL.read_text(encoding="utf-8")
    for heading, who in (
        ("## M1", "Part 3 agent"),
        ("## M2", "Part 3 agent"),
        ("## M3", "Part 3 agent"),
        ("## M4", "Part 3 agent"),
        ("## M5", "Part 3 agent"),
        ("## M6", "a named member of our team"),
        ("## M7", "the deployer"),
    ):
        assert heading in text
        section = text[text.index(heading) :]
        assert who.lower() in section[:400].lower() or who in section[:800]
    for item in ("U1", "U2", "U3", "U4", "U5", "U6", "U7", "U8"):
        assert item in text
    assert "| M8 |" not in text
    [m2] = [line for line in text.splitlines() if line.startswith("| M2 |")]
    for panel in ("Report and submission", "Ledger operations and health", "30 s"):
        assert panel in m2
