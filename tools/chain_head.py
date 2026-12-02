#!/usr/bin/env python3
"""Reset-aware external chain head (Phase 6 Part 1 Rules 1 to 6).

The chain-head workflow runs this tool once per run, after it has downloaded GET /healthz,
then the ledger export, then GET /healthz again. The tool decides whether the run passes and,
only if it does, appends lines to heads.jsonl in one write at the very end. It never prints a
hash or a payload value; it prints counts, seq numbers and reset counts, and it passes the
output of tools/verify_ledger.py through unchanged.

Usage:
    python chain_head.py --export FILE --healthz-before FILE --healthz-after FILE
        --heads FILE --taken-at TIME --base-url URL --run-id ID
        [--new-series --reason TEXT --actor NAME]

Rule 1. Both /healthz readings must be JSON objects with an integer reset_count, and the two
must be equal. Two different readings fail with "reset during download, run again". A missing
or unreadable file, a file that is not JSON, or a reset_count that is not an integer also
fails. Either way nothing is appended.

Rule 6. With --new-series, which needs a non-blank --reason and an --actor, the export is
verified without --anchor, and a new-series line and a head line are appended. Without
--new-series the tool never writes a new-series line, so a scheduled run never starts a series.

Rule 2. In anchor mode the heads file is read as it is. A head line is a line with "seq" and
"hash" and no "new_series" key, the same rule tools/verify_ledger.py --anchor uses. A head line
without reset_count takes the reset_count of the nearest new-series line, or the
new_reset_count of the nearest restart line, above it, or 0 if there is none. A file with no
head line fails with "no head line in heads file".

The reading is then compared with the last head's reset_count:

Rule 5. Lower: the run fails with "reset_count went backwards".

Rule 3. Equal: tools/verify_ledger.py runs with --anchor on the heads file, as before; its exit
status decides the run. On a pass one head line is appended.

Rule 4. Greater: tools/verify_ledger.py runs without --anchor and the export must verify. Then
the export's entry 1 must have a recorded_at later than the last head line's taken_at, compared
as parsed times, because a real reset reseeds entry 1 at the real time; otherwise the run fails
with "series restart refused: entry 1 is not newer than the last head". On a pass a restart line
and then a head line are appended, and a ::warning:: annotation names the number of resets.

The head line names the export's entry with the highest seq, as the workflow did before, and
has these keys in this order: taken_at, base_url, app_version, seq, hash, recorded_at, verify,
reset_count. app_version is the version field of the second /healthz reading. verify holds
valid, entries_checked and first_mismatch from the first line of tools/verify_ledger.py's
output. The restart line has these keys in this order: series_restart, old_reset_count,
new_reset_count, taken_at, run_id, previous_seq, previous_hash. It has no seq and no hash key,
so tools/verify_ledger.py --anchor skips it and reads the head line after it.

Exit status: 0 when the run passed, 1 when it failed, 2 on a usage error.

It uses only the Python standard library, like tools/verify_ledger.py, because the workflow
installs nothing.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

VERIFIER = Path(__file__).resolve().parent / "verify_ledger.py"
HEAD_KEYS = ("taken_at", "base_url", "app_version", "seq", "hash", "recorded_at", "verify")


class Failure(Exception):
    """The run fails with this message and appends nothing."""


@dataclass
class Reading:
    reset_count: int
    version: object


@dataclass
class Head:
    seq: int
    hash: str
    taken_at: str
    reset_count: int


@dataclass
class Verified:
    code: int
    result: dict[str, Any] | None


def main(argv: list[str]) -> int:
    args = _parse(argv)
    try:
        lines = _run(args)
    except Failure as exc:
        print(f"::error::{exc}")
        return 1
    _append(Path(args.heads), lines)
    last = lines[-1]
    print(
        f"appended {len(lines)} line(s); head seq={last['seq']} reset_count={last['reset_count']}"
    )
    return 0


def _parse(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="chain_head.py", description=__doc__.splitlines()[0])
    for name in ("--export", "--healthz-before", "--healthz-after", "--heads"):
        parser.add_argument(name, required=True)
    parser.add_argument("--taken-at", required=True)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--new-series", action="store_true")
    parser.add_argument("--reason", default="")
    parser.add_argument("--actor", default="")
    return parser.parse_args(argv)


def _run(args: argparse.Namespace) -> list[dict[str, Any]]:
    """Decide the run. Return the lines to append, or raise Failure."""
    before = _reading(args.healthz_before, "the first")
    after = _reading(args.healthz_after, "the second")
    if before.reset_count != after.reset_count:
        raise Failure(
            "reset during download, run again "
            f"(reset_count {before.reset_count} before the export, {after.reset_count} after)"
        )
    reset_count = after.reset_count
    print(f"reset_count={reset_count} version={after.version}")
    _parse_time(args.taken_at, "--taken-at")

    if args.new_series:
        return _new_series(args, reset_count, after)

    lines = _read_heads(Path(args.heads))
    head = _last_head(lines)
    print(f"last head: seq={head.seq} reset_count={head.reset_count}")
    if reset_count < head.reset_count:
        raise Failure(
            f"reset_count went backwards (last head {head.reset_count}, now {reset_count})"
        )
    if reset_count == head.reset_count:
        verified = _verify(args.export, args.heads)
        if verified.code != 0:
            raise Failure("the export does not match the last head")
        return [_head_line(args, after, reset_count, verified)]

    verified = _verify(args.export, None)
    if verified.code != 0:
        raise Failure("the export does not verify, so the series cannot restart")
    rows = _export_rows(args.export)
    first = [row for row in rows if row.get("seq") == 1]
    if len(first) != 1:
        raise Failure("series restart refused: the export has no single entry 1")
    recorded_at = _parse_time(first[0].get("recorded_at"), "entry 1's recorded_at")
    if not recorded_at > _parse_time(head.taken_at, "the last head's taken_at"):
        raise Failure("series restart refused: entry 1 is not newer than the last head")
    resets = reset_count - head.reset_count
    restart = {
        "series_restart": True,
        "old_reset_count": head.reset_count,
        "new_reset_count": reset_count,
        "taken_at": args.taken_at,
        "run_id": args.run_id,
        "previous_seq": head.seq,
        "previous_hash": head.hash,
    }
    print(
        f"::warning::the anchor series restarts after {resets} reset"
        f"{'' if resets == 1 else 's'} of the deployment (reset_count {head.reset_count} to "
        f"{reset_count}); compare with the booked windows"
    )
    return [restart, _head_line(args, after, reset_count, verified)]


def _new_series(
    args: argparse.Namespace, reset_count: int, reading: Reading
) -> list[dict[str, Any]]:
    if not args.reason.strip():
        raise Failure("new-series mode needs a reason")
    if not args.actor.strip():
        raise Failure("new-series mode needs an actor")
    previous: Head | None = None
    path = Path(args.heads)
    if path.exists():
        try:
            previous = _last_head(_read_heads(path))
        except Failure:
            previous = None
    verified = _verify(args.export, None)
    if verified.code != 0:
        raise Failure("the export does not verify, so no new series is started")
    first = {
        "new_series": True,
        "reason": args.reason,
        "reset_count": reset_count,
        "previous_seq": previous.seq if previous else None,
        "previous_hash": previous.hash if previous else None,
        "actor": args.actor,
    }
    return [first, _head_line(args, reading, reset_count, verified)]


def _reading(path: str, which: str) -> Reading:
    """One /healthz reading (Rule 1)."""
    try:
        with open(path, encoding="utf-8") as handle:
            body = json.load(handle)
    except OSError:
        raise Failure(f"unusable /healthz reading: {which} reading cannot be read") from None
    except (ValueError, RecursionError):
        raise Failure(f"unusable /healthz reading: {which} reading is not JSON") from None
    if not isinstance(body, dict):
        raise Failure(f"unusable /healthz reading: {which} reading is not a JSON object")
    count = body.get("reset_count")
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise Failure(f"unusable /healthz reading: {which} reading has no integer reset_count")
    return Reading(count, body.get("version"))


def _read_heads(path: Path) -> list[dict[str, Any]]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raise Failure("the heads file cannot be read") from None
    lines: list[dict[str, Any]] = []
    for number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except (ValueError, RecursionError):
            raise Failure(f"line {number} of the heads file is not valid JSON") from None
        if not isinstance(item, dict):
            raise Failure(f"line {number} of the heads file is not a JSON object")
        lines.append(item)
    return lines


def _last_head(lines: list[dict[str, Any]]) -> Head:
    """The last head line and its reset_count, own or inherited (Rule 2)."""
    inherited: object = 0
    head: Head | None = None
    for item in lines:
        if "new_series" in item:
            inherited = item.get("reset_count")
        elif item.get("series_restart") is True:
            inherited = item.get("new_reset_count")
        elif "seq" in item or "hash" in item:
            seq, entry_hash = item.get("seq"), item.get("hash")
            count = item.get("reset_count", inherited)
            if not (_is_count(seq) and isinstance(seq, int) and isinstance(entry_hash, str)):
                raise Failure("a head line in the heads file has no usable seq or hash")
            if not (_is_count(count) and isinstance(count, int)):
                raise Failure(f"the head line at seq {seq} has no usable reset_count")
            head = Head(seq, entry_hash, str(item.get("taken_at")), count)
    if head is None:
        raise Failure("no head line in heads file (a new series is started by hand)")
    return head


def _verify(export: str, heads: str | None) -> Verified:
    """Run the unchanged tools/verify_ledger.py and pass its output through."""
    command = [sys.executable, str(VERIFIER), export]
    if heads is not None:
        command += ["--anchor", heads]
    completed = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    sys.stdout.write(completed.stdout)
    sys.stderr.write(completed.stderr)
    sys.stdout.flush()
    sys.stderr.flush()
    result: dict[str, Any] | None = None
    first = completed.stdout.split("\n", 1)[0]
    try:
        parsed = json.loads(first)
        if isinstance(parsed, dict):
            result = parsed
    except ValueError:
        result = None
    return Verified(completed.returncode if result is not None else 1, result)


def _export_rows(export: str) -> list[dict[str, Any]]:
    try:
        with open(export, encoding="utf-8") as handle:
            rows = json.load(handle)
    except (OSError, ValueError, RecursionError):
        raise Failure("the export cannot be read") from None
    if not isinstance(rows, list) or not rows or not all(isinstance(r, dict) for r in rows):
        raise Failure("the export has no entries, so there is no head to record")
    return rows


def _head_line(
    args: argparse.Namespace, reading: Reading, reset_count: int, verified: Verified
) -> dict[str, Any]:
    """The new head: the export's entry with the highest seq, as the workflow chose it before."""
    rows = _export_rows(args.export)
    last = max(rows, key=lambda row: row["seq"])
    assert verified.result is not None
    line: dict[str, Any] = {
        "taken_at": args.taken_at,
        "base_url": args.base_url,
        "app_version": reading.version,
        "seq": last["seq"],
        "hash": last["hash"],
        "recorded_at": last["recorded_at"],
        "verify": {
            "valid": verified.result["valid"],
            "entries_checked": verified.result["entries_checked"],
            "first_mismatch": verified.result["first_mismatch"],
        },
        "reset_count": reset_count,
    }
    assert tuple(line)[: len(HEAD_KEYS)] == HEAD_KEYS
    return line


def _append(path: Path, lines: list[dict[str, Any]]) -> None:
    """Append every line in one write, so a run never leaves half of a pair behind."""
    text = "".join(json.dumps(item, separators=(",", ":")) + "\n" for item in lines)
    if path.exists() and path.stat().st_size > 0:
        with open(path, "rb") as handle:
            handle.seek(-1, 2)
            if handle.read(1) != b"\n":
                text = "\n" + text
    with open(path, "a", encoding="utf-8") as handle:
        handle.write(text)


def _is_count(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _parse_time(value: object, name: str) -> datetime:
    """A UTC time ending in Z, with or without fractional seconds, as an aware datetime."""
    if not isinstance(value, str) or not value.endswith("Z"):
        raise Failure(f"{name} is not a UTC time ending in Z")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError:
        raise Failure(f"{name} is not a UTC time ending in Z") from None
    return parsed.astimezone(UTC)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
