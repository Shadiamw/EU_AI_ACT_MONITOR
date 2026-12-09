#!/usr/bin/env python3
"""Guarded evidence runner for Phase 6 Part 3 (Final Cycle spec, Part 3 Rules 1 to 3).

Usage:
    python tools/evidence_run.py --booked-window \\
        --base-url https://eu-ai-act-monitor-api.fly.dev \\
        --expected-version <7-char commit> \\
        --receiver-url https://<public-host>/hook/<channel>

This is the only agent-built tool that resets the deployed service. It runs only in Part 3
stage 2, inside a booked window the user has declared open (Rule 10). It refuses without
--booked-window, if /healthz reports a null version or a version other than the one given,
if the receiver URL is missing or points at localhost or 127.0.0.1, or if any of
INGEST_KEY, REVIEWER_KEY, REVIEWER_2_KEY or VIEWER_KEY is missing from the environment.

Before it starts it prints that it resets the deployment about 190 times (twice in the
demo and once before each HTTP acceptance test) and that it advances the shared clock.
It then runs tools/demo_phase5.py and the HTTP acceptance runner, saves both outputs, the
JUnit file, /healthz before and after, and the start and end times under
docs/evidence/<date>-<version>/. It also writes performed-by.md there, which says that the
checks in the folder were performed by an AI agent, with the UTC date, the version /healthz
reported and the command line, which never holds a key. Every saved file has the key values
replaced. After the run it fails if any acceptance test was skipped. A demo output that does
not contain "DEATH by rev-2" fails Part 3 Rule 3.
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
KEY_NAMES = ("INGEST_KEY", "REVIEWER_KEY", "REVIEWER_2_KEY", "VIEWER_KEY")
LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1"})
RESET_WARNING = (
    "This run resets the deployment's data about 190 times: twice in the demo and once "
    "before each test of the HTTP acceptance runner. It also advances the shared clock."
)
RULE3_LINE = "DEATH by rev-2"


class Refused(Exception):
    """The runner will not start. The message names the reason, never a key."""


def _now() -> datetime:
    return datetime.now(UTC)


def _host(url: str) -> str:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    return host


def keys_from_env(environ: Mapping[str, str]) -> dict[str, str]:
    missing = [name for name in KEY_NAMES if not environ.get(name)]
    if missing:
        raise Refused("missing environment key(s): " + ", ".join(missing))
    return {name: environ[name] for name in KEY_NAMES}


def refuse_local_receiver(receiver_url: str) -> None:
    if not receiver_url:
        raise Refused("receiver URL is missing")
    host = _host(receiver_url)
    if host in LOCAL_HOSTS or "localhost" in receiver_url or "127.0.0.1" in receiver_url:
        raise Refused("receiver URL points at localhost or 127.0.0.1")


def fetch_healthz(base_url: str, opener: Callable[[str], tuple[int, bytes]] | None = None) -> Any:
    url = base_url.rstrip("/") + "/healthz"
    if opener is None:

        def opener(target: str) -> tuple[int, bytes]:
            try:
                with urllib.request.urlopen(target, timeout=30) as response:
                    return response.status, response.read()
            except urllib.error.HTTPError as exc:
                return exc.code, exc.read()
            except OSError as exc:
                raise Refused(f"/healthz could not be read ({type(exc).__name__})") from None

    status, body = opener(url)
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise Refused(f"/healthz returned unreadable JSON (HTTP {status})") from None
    if not isinstance(payload, dict):
        raise Refused("/healthz did not return a JSON object")
    return payload


def check_version(health: Mapping[str, Any], expected: str) -> None:
    version = health.get("version")
    if version is None:
        raise Refused("/healthz reports a null version")
    if version != expected:
        raise Refused(
            f"/healthz reports version {version}, a version other than the one given;"
            f" expected {expected}"
        )


def redact(text: str, keys: Mapping[str, str]) -> str:
    redacted = text
    for value in keys.values():
        if value:
            redacted = redacted.replace(value, "[redacted]")
    return redacted


def skipped_count(junit: Path) -> int:
    if not junit.is_file():
        return -1
    root = ET.parse(junit).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    return sum(int(suite.get("skipped", "0")) for suite in suites)


def parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--booked-window", action="store_true")
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--expected-version", required=True)
    parser.add_argument("--receiver-url", default="")
    parser.add_argument(
        "--evidence-root",
        default=str(ROOT / "docs" / "evidence"),
        help="folder that receives the dated evidence folder",
    )
    return parser.parse_args(argv)


def _write(path: Path, text: str, keys: Mapping[str, str]) -> None:
    path.write_text(redact(text, keys), encoding="utf-8")


def performed_by(started: datetime, version: str, argv: Sequence[str]) -> str:
    """The text of performed-by.md: who performed the checks in the folder (Part 3 Rule 14)."""
    command = shlex.join(["python", "tools/evidence_run.py", *argv])
    return (
        "# Performed by\n"
        "\n"
        "The checks in this folder were performed by an AI agent, not by a person.\n"
        "\n"
        f"- Date, UTC: {started.astimezone(UTC).date().isoformat()}\n"
        f"- Service version reported by /healthz: {version}\n"
        f"- Command line: `{command}`\n"
    )


def run(
    argv: Sequence[str] | None = None,
    *,
    environ: Mapping[str, str] | None = None,
    health_opener: Callable[[str], tuple[int, bytes]] | None = None,
    runner: Callable[..., subprocess.CompletedProcess[str]] | None = None,
    now: Callable[[], datetime] | None = None,
    out: Callable[[str], None] = print,
) -> int:
    arg_list = list(sys.argv[1:] if argv is None else argv)
    args = parse_args(arg_list)
    env_map = dict(os.environ if environ is None else environ)
    clock = now or _now
    execute = runner or subprocess.run

    if not args.booked_window:
        raise Refused("refusing to run without --booked-window")
    refuse_local_receiver(args.receiver_url)
    keys = keys_from_env(env_map)

    out(RESET_WARNING)

    health_before = fetch_healthz(args.base_url, health_opener)
    check_version(health_before, args.expected_version)

    started = clock()
    folder = Path(args.evidence_root) / f"{started.date().isoformat()}-{args.expected_version}"
    folder.mkdir(parents=True, exist_ok=True)
    _write(folder / "healthz-before.json", json.dumps(health_before, indent=2) + "\n", keys)
    _write(folder / "started-at.txt", started.isoformat() + "\n", keys)
    _write(
        folder / "performed-by.md",
        performed_by(started, str(health_before["version"]), arg_list),
        keys,
    )

    child_env = dict(env_map)
    child_env["BASE_URL"] = args.base_url.rstrip("/")
    child_env["WEBHOOK_SINK_URL"] = args.receiver_url
    child_env["WEBHOOK_SINK_READ_URL"] = args.receiver_url
    child_env["INGEST_KEY"] = keys["INGEST_KEY"]
    child_env["REVIEWER_KEY"] = keys["REVIEWER_KEY"]
    child_env["REVIEWER_2_KEY"] = keys["REVIEWER_2_KEY"]
    child_env["VIEWER_KEY"] = keys["VIEWER_KEY"]

    demo = execute(
        [sys.executable, str(ROOT / "tools" / "demo_phase5.py")],
        cwd=str(ROOT),
        env=child_env,
        capture_output=True,
        text=True,
    )
    demo_text = (demo.stdout or "") + (demo.stderr or "")
    _write(folder / "demo_phase5.txt", demo_text, keys)

    junit = folder / "acceptance.xml"
    pytest_cmd = [
        sys.executable,
        "-m",
        "pytest",
        "tests/acceptance",
        "--confcutdir=tests/acceptance",
        "-p",
        "no:cacheprovider",
        "-rs",
        f"--junitxml={junit}",
    ]
    acceptance = execute(
        pytest_cmd,
        cwd=str(ROOT),
        env=child_env,
        capture_output=True,
        text=True,
    )
    acceptance_text = (acceptance.stdout or "") + (acceptance.stderr or "")
    _write(folder / "acceptance.txt", acceptance_text, keys)
    if junit.is_file():
        _write(junit, junit.read_text(encoding="utf-8"), keys)

    health_after = fetch_healthz(args.base_url, health_opener)
    _write(folder / "healthz-after.json", json.dumps(health_after, indent=2) + "\n", keys)
    ended = clock()
    _write(folder / "ended-at.txt", ended.isoformat() + "\n", keys)

    failed = False
    if demo.returncode != 0:
        out("demo_phase5.py failed")
        failed = True
    if RULE3_LINE not in demo_text:
        out("demo output does not contain 'DEATH by rev-2' (Part 3 Rule 3)")
        failed = True
    if acceptance.returncode != 0:
        out("HTTP acceptance runner failed")
        failed = True
    skipped = skipped_count(junit)
    if skipped != 0:
        out(f"{skipped} acceptance test(s) skipped")
        failed = True
    out(f"evidence saved under {folder}")
    return 1 if failed else 0


def main(argv: Sequence[str] | None = None) -> int:
    try:
        return run(argv)
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
