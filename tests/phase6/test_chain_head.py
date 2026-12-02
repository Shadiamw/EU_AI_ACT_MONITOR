"""Phase 6 Part 1 Rules 1 to 6: tools/chain_head.py, the reset-aware chain head.

Every test runs the tool as a real process, with the same Python, on files written to a
temporary directory, as the chain-head workflow runs it. Exports are built from
tests/fixtures/fixture_export.json and rehashed with the server's own hash functions, as
tests/ledger_ops/test_anchor.py does. tests/fixtures/phase6/heads_2026-11-22.jsonl is the real
heads.jsonl of the chain-heads branch, copied byte for byte on 2 December 2026.

Expected values are reasoned out from the rules in comments; they are not copied from output.
"""

from __future__ import annotations

import ast
import copy
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from app.ledger.canonical import GENESIS_PREV_HASH, canonical_json, compute_hash
from tests.script_helpers import fixture_rows

ROOT = Path(__file__).resolve().parent.parent.parent
TOOL = ROOT / "tools" / "chain_head.py"
VERIFIER = ROOT / "tools" / "verify_ledger.py"
REAL_HEADS = ROOT / "tests" / "fixtures" / "phase6" / "heads_2026-11-22.jsonl"
# Line 2 of the real heads file, as recorded in docs/phase6/part1_decisions.md section 3.
REAL_HEAD_HASH = "42e5b1399c83fe474c026f82cec8f7f875a57addd44b6af3828361c0a2f194b6"
HEX_64 = re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{64}(?![0-9a-fA-F])")

TAKEN_AT = "2026-12-03T14:05:09Z"
BASE_URL = "https://monitor.example"
RUN_ID = "4242"
RESTART_KEYS = [
    "series_restart",
    "old_reset_count",
    "new_reset_count",
    "taken_at",
    "run_id",
    "previous_seq",
    "previous_hash",
]
HEAD_KEYS = [
    "taken_at",
    "base_url",
    "app_version",
    "seq",
    "hash",
    "recorded_at",
    "verify",
    "reset_count",
]
NEW_SERIES_KEYS = ["new_series", "reason", "reset_count", "previous_seq", "previous_hash", "actor"]


@dataclass
class Run:
    code: int
    output: str  # stdout followed by stderr


def run_tool(args: list[str]) -> Run:
    """Run tools/chain_head.py as a real process. No case may print a hash."""
    completed = subprocess.run(
        [sys.executable, str(TOOL), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )
    output = completed.stdout + completed.stderr
    assert "Traceback" not in output, output
    assert HEX_64.search(output) is None, output
    return Run(completed.returncode, output)


def rehash(rows: list[dict[str, Any]], start: int = 0) -> list[dict[str, Any]]:
    """Recompute prev_hash and hash from row index `start` on, so the chain is valid again."""
    rows = copy.deepcopy(rows)
    prev_hash = GENESIS_PREV_HASH if start == 0 else rows[start - 1]["hash"]
    for row in rows[start:]:
        canonical = canonical_json(
            seq=row["seq"],
            entry_type=row["entry_type"],
            actor_id=row["actor_id"],
            subject_id=row["subject_id"],
            payload=row["payload"],
            recorded_at=row["recorded_at"],
        )
        row["prev_hash"] = prev_hash
        row["hash"] = compute_hash(prev_hash, canonical)
        prev_hash = row["hash"]
    return rows


def chain(length: int = 3, day: str = "2026-09-27") -> list[dict[str, Any]]:
    """The fixture's entries, moved to `day`, then EVENT_VIEWED entries up to `length`, valid.

    A real reset reseeds entry 1 at the real time, so a chain after a reset is the fixture
    moved to a later day.
    """
    rows = fixture_rows()
    for row in rows:
        row["recorded_at"] = day + row["recorded_at"][10:]
    for seq in range(4, length + 1):
        rows.append(
            {
                "seq": seq,
                "entry_type": "EVENT_VIEWED",
                "actor_id": "viewer-1",
                "subject_id": "evt-7f3a",
                "payload": {},
                "recorded_at": f"{day}T10:{seq:02d}:00.000Z",
                "prev_hash": "",
                "hash": "",
            }
        )
    return rehash(rows)


def head_line(seq: int, entry_hash: str, taken_at: str = "2026-11-12T03:17:00Z") -> dict[str, Any]:
    """A head line as today's workflow writes it: no reset_count."""
    return {
        "taken_at": taken_at,
        "base_url": BASE_URL,
        "app_version": "767d657",
        "seq": seq,
        "hash": entry_hash,
        "recorded_at": "2026-11-12T02:00:00.000Z",
        "verify": {"valid": True, "entries_checked": seq, "first_mismatch": None},
    }


def new_series_line(reset_count: int) -> dict[str, Any]:
    return {
        "new_series": True,
        "reason": "First head of the anchor series",
        "reset_count": reset_count,
        "previous_seq": None,
        "previous_hash": None,
        "actor": "someone",
    }


@dataclass
class Case:
    """The files of one run in a temporary directory."""

    path: Path

    @property
    def heads(self) -> Path:
        return self.path / "heads.jsonl"

    @property
    def export(self) -> Path:
        return self.path / "export.json"

    @property
    def before(self) -> Path:
        return self.path / "healthz_before.json"

    @property
    def after(self) -> Path:
        return self.path / "healthz_after.json"

    def write_heads(self, lines: list[dict[str, Any]]) -> bytes:
        text = "".join(json.dumps(line, separators=(",", ":")) + "\n" for line in lines)
        self.heads.write_text(text, encoding="utf-8")
        return self.heads.read_bytes()

    def write_export(self, rows: list[dict[str, Any]]) -> None:
        self.export.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")

    def write_healthz(self, before: object, after: object | None = None) -> None:
        after = before if after is None else after
        for path, reading in ((self.before, before), (self.after, after)):
            body = {"version": "e7aeb96", "reset_count": reading, "pending_deliveries": 0}
            path.write_text(json.dumps(body), encoding="utf-8")

    def args(self, *extra: str) -> list[str]:
        return [
            "--export",
            str(self.export),
            "--healthz-before",
            str(self.before),
            "--healthz-after",
            str(self.after),
            "--heads",
            str(self.heads),
            "--taken-at",
            TAKEN_AT,
            "--base-url",
            BASE_URL,
            "--run-id",
            RUN_ID,
            *extra,
        ]

    def run(self, *extra: str) -> Run:
        return run_tool(self.args(*extra))

    def lines(self) -> list[dict[str, Any]]:
        return [json.loads(line) for line in self.heads.read_text(encoding="utf-8").splitlines()]


@pytest.fixture
def case(tmp_path: Path) -> Case:
    return Case(tmp_path)


def appended(case: Case, before: bytes) -> list[dict[str, Any]]:
    """The lines a run appended: the file must still start with exactly its old bytes."""
    now = case.heads.read_bytes()
    assert now.startswith(before)
    added = now[len(before) :].decode("utf-8")
    assert added == "" or added.endswith("\n")
    return [json.loads(line) for line in added.splitlines()]


def assert_head(line: dict[str, Any], row: dict[str, Any], reset_count: int) -> None:
    """A head line names the export's last entry and carries reset_count (Rule 2)."""
    assert list(line) == HEAD_KEYS
    assert line["taken_at"] == TAKEN_AT
    assert line["base_url"] == BASE_URL
    assert line["app_version"] == "e7aeb96"
    assert line["seq"] == row["seq"]
    assert line["hash"] == row["hash"]
    assert line["recorded_at"] == row["recorded_at"]
    assert line["verify"] == {"valid": True, "entries_checked": row["seq"], "first_mismatch": None}
    assert type(line["reset_count"]) is int and line["reset_count"] == reset_count


# Rule 3: tampering case, equal reset_count.


def test_equal_reset_count_and_the_head_entry_present_passes(case: Case) -> None:
    rows = chain(5)
    old = case.write_heads([new_series_line(5), head_line(3, rows[2]["hash"])])
    case.write_export(rows)
    # The head line inherits 5 from the new-series line above it; both readings are 5.
    case.write_healthz(5)
    run = case.run()
    assert run.code == 0, run.output
    assert "anchor: OK seq=3" in run.output
    [line] = appended(case, old)
    assert_head(line, rows[4], 5)


def test_equal_reset_count_and_a_forged_head_entry_fails_as_today(case: Case) -> None:
    rows = chain(5)
    old = case.write_heads([new_series_line(0), head_line(3, rows[2]["hash"])])
    forged = copy.deepcopy(rows)
    forged[2]["actor_id"] = "viewer-2"
    case.write_export(rehash(forged, 2))  # a valid chain, but entry 3 has another hash
    case.write_healthz(0)
    run = case.run()
    assert run.code == 1, run.output
    # verify_ledger's own output is passed through unchanged.
    assert '{"valid": true, "entries_checked": 5, "first_mismatch": null}' in run.output
    assert "anchor: MISMATCH seq=3" in run.output
    assert appended(case, old) == []


def test_equal_reset_count_and_the_head_entry_missing_fails(case: Case) -> None:
    rows = chain(5)
    old = case.write_heads([new_series_line(0), head_line(5, rows[4]["hash"])])
    case.write_export(rows[:3])  # a valid chain that stops below the head
    case.write_healthz(0)
    run = case.run()
    assert run.code == 1, run.output
    assert "anchor: MISMATCH seq=5" in run.output
    assert appended(case, old) == []


# Rule 4: reset case, raised reset_count.


def test_a_raised_reset_count_with_a_newer_entry_1_restarts_the_series(case: Case) -> None:
    old_rows = chain(5)
    old = case.write_heads([new_series_line(0), head_line(5, old_rows[4]["hash"])])
    rows = chain(4, day="2026-11-23")  # reseeded after the head's taken_at of 2026-11-12
    case.write_export(rows)
    case.write_healthz(2)
    run = case.run()
    assert run.code == 0, run.output
    restart, head = appended(case, old)
    assert list(restart) == RESTART_KEYS
    assert restart == {
        "series_restart": True,
        "old_reset_count": 0,
        "new_reset_count": 2,
        "taken_at": TAKEN_AT,
        "run_id": RUN_ID,
        "previous_seq": 5,
        "previous_hash": old_rows[4]["hash"],
    }
    assert "seq" not in restart and "hash" not in restart
    assert_head(head, rows[3], 2)
    warnings = [line for line in run.output.splitlines() if line.startswith("::warning::")]
    assert len(warnings) == 1, run.output
    assert "2 resets" in warnings[0]


def test_a_raised_reset_count_on_an_old_chain_is_refused(case: Case) -> None:
    rows = chain(5)  # entry 1 is from 2026-09-27, older than the head's taken_at
    old = case.write_heads([new_series_line(0), head_line(5, rows[4]["hash"])])
    case.write_export(rows)
    case.write_healthz(1)
    run = case.run()
    assert run.code == 1, run.output
    assert "series restart refused: entry 1 is not newer than the last head" in run.output
    assert appended(case, old) == []


def test_a_raised_reset_count_with_a_tampered_export_fails(case: Case) -> None:
    old = case.write_heads([new_series_line(0), head_line(3, chain()[2]["hash"])])
    rows = chain(4, day="2026-11-23")
    rows[1]["actor_id"] = "sys-43"  # changed without rehashing: entry 2 no longer verifies
    case.write_export(rows)
    case.write_healthz(3)
    run = case.run()
    assert run.code == 1, run.output
    assert '"valid": false' in run.output
    assert appended(case, old) == []


@pytest.mark.parametrize(
    ("recorded_at", "passes"),
    [
        # Same second as the head's taken_at of 10:00:00Z. As strings, "10:00:00.500Z" sorts
        # before "10:00:00Z", because "." comes before "Z"; as times it is half a second later.
        ("10:00:00.500Z", True),
        ("10:00:00.000Z", False),  # the same instant is not later
        ("09:59:59.999Z", False),
    ],
)
def test_entry_1_is_compared_as_a_parsed_time(case: Case, recorded_at: str, passes: bool) -> None:
    old = case.write_heads(
        [new_series_line(0), head_line(3, chain()[2]["hash"], "2026-11-23T10:00:00Z")]
    )
    rows = fixture_rows()
    rows[0]["recorded_at"] = "2026-11-23T" + recorded_at
    for row in rows[1:]:
        row["recorded_at"] = "2026-11-23T11" + row["recorded_at"][13:]
    case.write_export(rehash(rows))
    case.write_healthz(1)
    run = case.run()
    if passes:
        assert run.code == 0, run.output
        assert [line.get("series_restart") for line in appended(case, old)] == [True, None]
    else:
        assert run.code == 1, run.output
        assert "series restart refused: entry 1 is not newer than the last head" in run.output
        assert appended(case, old) == []


# Rule 5: counter went backwards.


def test_a_lower_reset_count_fails(case: Case) -> None:
    rows = chain(5)
    old = case.write_heads([new_series_line(4), head_line(3, rows[2]["hash"])])
    case.write_export(rows)
    case.write_healthz(3)
    run = case.run()
    assert run.code == 1, run.output
    assert "reset_count went backwards" in run.output
    assert appended(case, old) == []


# Rule 2: the heads file, including the real one from 22 November 2026.


def test_the_real_heads_file_restarts_for_190_resets_and_then_takes_the_equal_case(
    case: Case,
) -> None:
    old = REAL_HEADS.read_bytes()
    case.heads.write_bytes(old)
    lines = case.lines()
    assert len(lines) == 2 and lines[1]["hash"] == REAL_HEAD_HASH
    assert "reset_count" not in lines[1]  # it inherits 0 from line 1
    rows = chain(14, day="2026-11-23")  # reseeded after the head's taken_at, 2026-11-22T23:24:37Z
    case.write_export(rows)
    case.write_healthz(190)
    run = case.run()
    assert run.code == 0, run.output
    restart, head = appended(case, old)
    assert restart == {
        "series_restart": True,
        "old_reset_count": 0,
        "new_reset_count": 190,
        "taken_at": TAKEN_AT,
        "run_id": RUN_ID,
        "previous_seq": 3,
        "previous_hash": REAL_HEAD_HASH,
    }
    assert_head(head, rows[13], 190)
    assert any(
        line.startswith("::warning::") and "190 resets" in line for line in run.output.splitlines()
    ), run.output

    # The next run, with no reset in between: the head after the restart has 190, so the
    # equal case applies and verify_ledger --anchor checks the new head.
    middle = case.heads.read_bytes()
    longer = chain(16, day="2026-11-23")
    case.write_export(longer)
    run = case.run()
    assert run.code == 0, run.output
    assert "anchor: OK seq=14" in run.output
    assert "::warning::" not in run.output
    [line] = appended(case, middle)
    assert_head(line, longer[15], 190)


def test_a_head_line_after_a_restart_line_inherits_new_reset_count(case: Case) -> None:
    rows = chain(5, day="2026-11-23")
    restart = {
        "series_restart": True,
        "old_reset_count": 0,
        "new_reset_count": 7,
        "taken_at": "2026-11-24T09:00:00Z",
        "run_id": "1",
        "previous_seq": 3,
        "previous_hash": REAL_HEAD_HASH,
    }
    old = case.write_heads([new_series_line(0), restart, head_line(3, rows[2]["hash"])])
    case.write_export(rows)
    case.write_healthz(7)
    run = case.run()
    assert run.code == 0, run.output
    assert "anchor: OK seq=3" in run.output
    [line] = appended(case, old)
    assert_head(line, rows[4], 7)


def test_a_head_line_with_its_own_reset_count_uses_it(case: Case) -> None:
    rows = chain(5)
    head = head_line(3, rows[2]["hash"])
    head["reset_count"] = 9
    old = case.write_heads([new_series_line(0), head])
    case.write_export(rows)
    case.write_healthz(9)
    run = case.run()
    assert run.code == 0, run.output
    [line] = appended(case, old)
    assert_head(line, rows[4], 9)


def test_the_unchanged_verifier_reads_the_head_after_a_restart(case: Case) -> None:
    case.heads.write_bytes(REAL_HEADS.read_bytes())
    rows = chain(14, day="2026-11-23")
    case.write_export(rows)
    case.write_healthz(190)
    assert case.run().code == 0
    completed = subprocess.run(
        [sys.executable, str(VERIFIER), str(case.export), "--anchor", str(case.heads)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    assert completed.stdout.splitlines()[-1] == "anchor: OK seq=14"


# Rule 1: where reset_count comes from.


def test_readings_that_differ_fail_and_leave_the_heads_file_unchanged(case: Case) -> None:
    rows = chain(5, day="2026-11-23")
    old = case.write_heads([new_series_line(0), head_line(3, chain()[2]["hash"])])
    case.write_export(rows)
    case.write_healthz(190, 191)
    run = case.run()
    assert run.code == 1, run.output
    assert "reset during download, run again" in run.output
    assert case.heads.read_bytes() == old


@pytest.mark.parametrize(
    "bad",
    ["missing", "not json", "no reset_count", "string", "float", "boolean", "not an object"],
)
@pytest.mark.parametrize("which", ["before", "after"])
def test_an_unusable_healthz_reading_fails_and_appends_nothing(
    case: Case, bad: str, which: str
) -> None:
    rows = chain(5)
    old = case.write_heads([new_series_line(0), head_line(3, rows[2]["hash"])])
    case.write_export(rows)
    case.write_healthz(0)
    path = case.before if which == "before" else case.after
    if bad == "missing":
        path.unlink()
    elif bad == "not json":
        path.write_text("<html>bad gateway</html>", encoding="utf-8")
    elif bad == "not an object":
        path.write_text("[0]", encoding="utf-8")
    else:
        value: object = {"no reset_count": None, "string": "0", "float": 0.0, "boolean": False}[bad]
        body: dict[str, object] = {"version": "e7aeb96"}
        if bad != "no reset_count":
            body["reset_count"] = value
        path.write_text(json.dumps(body), encoding="utf-8")
    run = case.run()
    assert run.code == 1, run.output
    assert "unusable /healthz reading" in run.output
    assert case.heads.read_bytes() == old


# Rule 6: first head.


def test_a_heads_file_with_no_head_line_fails_in_anchor_mode(case: Case) -> None:
    old = case.write_heads([new_series_line(0)])
    case.write_export(chain(3))
    case.write_healthz(0)
    # A reason and an actor without --new-series change nothing: no series is started.
    run = case.run("--reason", "a reason", "--actor", "someone")
    assert run.code == 1, run.output
    assert "no head line in heads file" in run.output
    assert case.heads.read_bytes() == old


def test_an_empty_heads_file_fails_in_anchor_mode(case: Case) -> None:
    case.heads.write_bytes(b"")
    case.write_export(chain(3))
    case.write_healthz(0)
    run = case.run()
    assert run.code == 1, run.output
    assert "no head line in heads file" in run.output
    assert case.heads.read_bytes() == b""


@pytest.mark.parametrize("reason", [None, "", "   "])
def test_new_series_mode_needs_a_reason(case: Case, reason: str | None) -> None:
    case.heads.write_bytes(b"")
    case.write_export(chain(3))
    case.write_healthz(0)
    extra = ["--new-series", "--actor", "someone"]
    if reason is not None:
        extra += ["--reason", reason]
    run = case.run(*extra)
    assert run.code == 1, run.output
    assert "new-series mode needs a reason" in run.output
    assert case.heads.read_bytes() == b""


def test_new_series_mode_writes_the_new_series_line_and_a_head(case: Case) -> None:
    # An empty heads file: verify_ledger --anchor would stop with "no head line", so a pass
    # shows the export was verified without --anchor.
    case.heads.write_bytes(b"")
    rows = chain(4)
    case.write_export(rows)
    case.write_healthz(7)
    run = case.run("--new-series", "--reason", "First head after the reset", "--actor", "someone")
    assert run.code == 0, run.output
    assert "anchor:" not in run.output
    first, head = case.lines()
    assert list(first) == NEW_SERIES_KEYS
    assert first == {
        "new_series": True,
        "reason": "First head after the reset",
        "reset_count": 7,
        "previous_seq": None,
        "previous_hash": None,
        "actor": "someone",
    }
    assert_head(head, rows[3], 7)


def test_new_series_mode_still_needs_a_valid_export(case: Case) -> None:
    case.heads.write_bytes(b"")
    rows = chain(4)
    rows[2]["actor_id"] = "viewer-2"  # changed without rehashing: entry 3 no longer verifies
    case.write_export(rows)
    case.write_healthz(7)
    run = case.run("--new-series", "--reason", "First head", "--actor", "someone")
    assert run.code == 1, run.output
    assert case.heads.read_bytes() == b""


def test_anchor_mode_never_writes_a_new_series_line(case: Case) -> None:
    case.heads.write_bytes(REAL_HEADS.read_bytes())
    case.write_export(chain(14, day="2026-11-23"))
    case.write_healthz(190)
    assert case.run().code == 0
    assert [line for line in case.lines()[2:] if "new_series" in line] == []


# The tool itself.


def test_the_tool_imports_only_the_standard_library() -> None:
    tree = ast.parse(TOOL.read_text(encoding="utf-8"))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "no relative imports"
            assert node.module is not None
            modules.add(node.module.split(".")[0])
    assert modules, "the tool imports nothing"
    assert modules <= set(sys.stdlib_module_names), modules - set(sys.stdlib_module_names)


def test_no_case_prints_a_hash(case: Case) -> None:
    # run_tool already refuses any 64-character hex string in every case above. This test
    # names the rule and checks the three outcomes that handle a hash most: a restart, a
    # forged head and an equal pass.
    case.heads.write_bytes(REAL_HEADS.read_bytes())
    case.write_export(chain(14, day="2026-11-23"))
    case.write_healthz(190)
    outputs = [case.run().output]
    case.write_export(chain(15, day="2026-11-23"))
    outputs.append(case.run().output)
    forged = chain(15, day="2026-11-23")
    forged[13]["actor_id"] = "viewer-2"
    case.write_export(rehash(forged, 13))
    outputs.append(case.run().output)
    assert "anchor: MISMATCH seq=15" in outputs[2]
    for output in outputs:
        assert HEX_64.search(output) is None, output


# The workflow, .github/workflows/chain-head.yml, read as text (Rule 1 and the tool's use).

WORKFLOW = ROOT / ".github" / "workflows" / "chain-head.yml"


def _workflow_step(name: str) -> str:
    """The text of one workflow step, from its `- name:` line to the next step."""
    text = WORKFLOW.read_text(encoding="utf-8")
    match = re.search(
        rf"^      - name: {re.escape(name)}\n(.*?)(?=^      - |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    assert match, f"no step {name!r} in chain-head.yml"
    return match.group(1)


def test_the_viewer_key_is_read_only_in_the_download_step_and_never_echoed() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    assert text.count("POD_VIEWER_KEY }}") == 1, text
    download = _workflow_step("Download the export and /healthz")
    env = download.split("        run: |", 1)[0]
    assert "VIEWER_KEY: ${{ secrets.POD_VIEWER_KEY }}" in env, download
    for line in text.splitlines():
        if re.search(r"\b(echo|printf)\b", line):
            assert "$VIEWER_KEY" not in line and "${VIEWER_KEY" not in line, line


def test_the_download_step_reads_healthz_before_and_after_the_export() -> None:
    download = _workflow_step("Download the export and /healthz")
    before = download.find('"$RUNNER_TEMP/healthz_before.json"')
    export = download.find('"$RUNNER_TEMP/export.json"')
    after = download.find('"$RUNNER_TEMP/healthz_after.json"')
    assert -1 < before < export < after, download
    # Each of the three downloads is checked for HTTP 200 and fails the step otherwise.
    assert download.count("curl ") == 3, download
    assert download.count("-w '%{http_code}'") == 3, download
    checks = re.findall(r'if \[ "\$\w+_code" != "200" \]; then\n\s+echo "::error::', download)
    assert len(checks) == 3, download
    assert download.count("exit 1") == 4, download  # the missing key, and the three downloads


def test_one_step_runs_chain_head_py_and_no_inline_append_remains() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    assert text.count("python main/tools/chain_head.py") == 1, text
    assert "- name: Append the new head" not in text
    assert '"heads/heads.jsonl", "a"' not in text
    assert "--anchor heads/heads.jsonl" not in text  # chain_head.py runs the verifier now
    step = _workflow_step("Check the export and append the new head")
    for option in (
        '--export "$RUNNER_TEMP/export.json"',
        '--healthz-before "$RUNNER_TEMP/healthz_before.json"',
        '--healthz-after "$RUNNER_TEMP/healthz_after.json"',
        "--heads heads/heads.jsonl",
        '--taken-at "$(cat "$RUNNER_TEMP/taken_at.txt")"',
        '--base-url "$BASE_URL"',
        '--run-id "$GITHUB_RUN_ID"',
        '--new-series --reason "$REASON" --actor "$ACTOR"',
    ):
        assert option in step, option


def test_the_cleanup_step_removes_both_healthz_readings() -> None:
    cleanup = _workflow_step("Remove the downloaded files")
    assert "if: always()" in cleanup
    for name in ("export.json", "healthz_before.json", "healthz_after.json", "taken_at.txt"):
        assert f'"$RUNNER_TEMP/{name}"' in cleanup, name
