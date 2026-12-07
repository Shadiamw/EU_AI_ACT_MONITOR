#!/usr/bin/env python3
"""Compare a ledger export from before an erasure with the export from after it (M5).

Usage:
    python tools/check_erasure_chain.py BEFORE.json AFTER.json [--event-id ID] [--out FILE]

Reports whether every earlier entry is unchanged, whether exactly one RECORD_ERASED entry
for that event was added among the new entries, and whether tools/verify_ledger.py finds
both exports valid. Prints pass or fail and, with --out, saves the same text. The tool
does not record the M5 result; whoever performs M5 does.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
VERIFIER = ROOT / "tools" / "verify_ledger.py"


def load_export(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError(f"{path} is not a JSON array")
    entries: list[dict[str, Any]] = []
    for item in payload:
        if not isinstance(item, dict):
            raise ValueError(f"{path} holds a non-object entry")
        entries.append(item)
    return entries


def verify_file(path: Path) -> tuple[bool, str]:
    run = subprocess.run(
        [sys.executable, str(VERIFIER), str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    valid = False
    try:
        parsed = json.loads(run.stdout)
        valid = parsed.get("valid") is True and run.returncode == 0
    except json.JSONDecodeError:
        valid = False
    detail = (run.stdout or "").strip() or (run.stderr or "").strip() or f"exit {run.returncode}"
    return valid, detail


def infer_event_id(before: list[dict[str, Any]], after: list[dict[str, Any]]) -> str | None:
    new = after[len(before) :]
    ids = {
        str(entry.get("subject_id"))
        for entry in new
        if entry.get("entry_type") == "RECORD_ERASED" and entry.get("subject_id")
    }
    if len(ids) == 1:
        return ids.pop()
    return None


def check(before_path: Path, after_path: Path, event_id: str | None) -> tuple[bool, list[str]]:
    before = load_export(before_path)
    after = load_export(after_path)
    lines: list[str] = []
    ok = True

    if len(after) < len(before):
        lines.append("fail: the later export is shorter than the earlier one")
        ok = False
        earlier_ok = False
    else:
        earlier_ok = after[: len(before)] == before
        lines.append("earlier entries unchanged: " + ("yes" if earlier_ok else "no"))
        if not earlier_ok:
            ok = False

    target = event_id or infer_event_id(before, after)
    new = after[len(before) :] if len(after) >= len(before) else after
    erased = [
        entry
        for entry in new
        if entry.get("entry_type") == "RECORD_ERASED"
        and (target is None or entry.get("subject_id") == target)
    ]
    lines.append(
        f"RECORD_ERASED entries for {target or 'the event'} among the new entries: {len(erased)}"
    )
    if target is None or len(erased) != 1:
        ok = False

    before_valid, before_detail = verify_file(before_path)
    after_valid, after_detail = verify_file(after_path)
    lines.append(f"verify before: {'valid' if before_valid else 'invalid'} ({before_detail})")
    lines.append(f"verify after: {'valid' if after_valid else 'invalid'} ({after_detail})")
    if not before_valid or not after_valid:
        ok = False

    lines.append("pass" if ok else "fail")
    return ok, lines


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--event-id")
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    try:
        ok, lines = check(Path(args.before), Path(args.after), args.event_id)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        lines = [f"fail: {exc}", "fail"]
        ok = False
    text = "\n".join(lines) + "\n"
    sys.stdout.write(text)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
