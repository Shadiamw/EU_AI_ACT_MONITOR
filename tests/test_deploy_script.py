"""scripts/deploy-fly.sh deploys a committed tree and names its commit (Phase 6 Part 1 Rule 9).

/healthz shows APP_VERSION, which the Dockerfile takes from the build argument GIT_SHA. The
script must pass the 7-character short commit of HEAD as that argument, and must stop before any
fly call when the working tree has uncommitted changes, because the image is built from the
working tree. Both checks read the script as text; nothing in it is run.
"""

from __future__ import annotations

import re
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "deploy-fly.sh"
DIRTY_MESSAGE = "the working tree has uncommitted changes; commit them before deploying"


def _lines() -> list[str]:
    return SCRIPT.read_text(encoding="utf-8").splitlines()


def _first_fly_call(lines: list[str]) -> int:
    """The index of the first line that runs the fly command, ignoring comments and echo."""
    for index, line in enumerate(lines):
        code = line.strip()
        if code.startswith("#") or code.startswith("echo"):
            continue
        if re.search(r"(?<![\w./-])fly\s+\w", code):
            return index
    raise AssertionError("no fly call in deploy-fly.sh")


def test_fly_deploy_passes_the_seven_character_head_commit_as_git_sha() -> None:
    lines = _lines()
    assigned = [i for i, line in enumerate(lines) if line.strip().startswith("GIT_SHA=")]
    assert assigned, "deploy-fly.sh never sets GIT_SHA"
    assert lines[assigned[0]].strip() == 'GIT_SHA="$(git rev-parse HEAD | cut -c1-7)"'
    deploys = [i for i, line in enumerate(lines) if line.strip().startswith("fly deploy ")]
    assert len(deploys) == 1, deploys
    assert assigned[0] < deploys[0]
    expected = 'fly deploy -a "$APP" --ha=false --build-arg GIT_SHA="$GIT_SHA"'
    assert lines[deploys[0]].strip() == expected


def test_the_script_stops_on_uncommitted_changes_before_any_fly_call() -> None:
    lines = _lines()
    checks = [i for i, line in enumerate(lines) if "git status --porcelain" in line]
    assert checks, "deploy-fly.sh never runs git status --porcelain"
    check = checks[0]
    block = "\n".join(lines[check : check + 6])
    assert DIRTY_MESSAGE in block, block
    assert re.search(r"^\s*exit 1$", block, re.MULTILINE), block
    assert check < _first_fly_call(lines)
