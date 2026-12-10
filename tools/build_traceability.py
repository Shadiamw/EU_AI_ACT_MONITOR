"""Build docs/traceability.md: the status of every REQ and AC, computed from recorded evidence.

    python tools/build_traceability.py            # write docs/traceability.md
    python tools/build_traceability.py --check    # exit 1 if the committed file is stale

Inputs, all in this repository: the tests that tools/check_acceptance.py names for each
criterion, the code and manual-check tables below, and the results table of
docs/manual_checks_phase5.md. Nothing is read from the network and nothing is guessed: a
status says "partial" and names what is missing until the evidence is recorded (Phase 6 Part 4
Rule 5, General Rule 6). Whoever records a result rebuilds this file in the same commit.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANUAL = ROOT / "docs" / "manual_checks_phase5.md"
OUTPUT = ROOT / "docs" / "traceability.md"

try:
    from tools import check_acceptance
except ModuleNotFoundError:  # run as `python tools/build_traceability.py`
    sys.path.insert(0, str(ROOT))
    from tools import check_acceptance

AUTOMATED = "complete on automated evidence"
BY_PERSON = "complete, performed by a person"
BY_AGENT = "complete, performed by an AI agent"
PARTIAL = "partial"

NOTE = (
    "Complete, performed by an AI agent means an AI agent did the manual check. Whether that "
    "satisfies the criterion's wording on manual checks awaits the instructor's ruling."
)

REQS = (
    "REQ-01",
    "REQ-02",
    "REQ-03",
    "REQ-04",
    "REQ-05",
    "REQ-06",
    "REQ-07",
    "REQ-08a",
    "REQ-08b",
    "REQ-09",
    "REQ-10",
    "REQ-11",
    "REQ-12",
    "REQ-13",
    "REQ-14",
    "REQ-15",
    "REQ-16",
)
ACS = tuple(f"AC-{n:02d}" for n in range(1, 19))

# The REQ-to-AC map of Project Requirements.docx (Part 4 Rule 5): each criterion's heading there
# names its requirements, "AC-01(REQ-01)" to "AC-18(REQ-16)". AC-16 alone names eight
# requirements, at line 157 of the document as plain text. Read on 7 December 2026.
SOURCE = "Project Requirements.docx"
AC_TO_REQ: dict[str, tuple[str, ...]] = {
    "AC-01": ("REQ-01",),
    "AC-02": ("REQ-02",),
    "AC-03": ("REQ-03",),
    "AC-04": ("REQ-04",),
    "AC-05": ("REQ-05",),
    "AC-06": ("REQ-06",),
    "AC-07": ("REQ-07",),
    "AC-08": ("REQ-08a",),
    "AC-09": ("REQ-08b",),
    "AC-10": ("REQ-09",),
    "AC-11": ("REQ-10",),
    "AC-12": ("REQ-11",),
    "AC-13": ("REQ-12",),
    "AC-14": ("REQ-13",),
    "AC-15": ("REQ-14",),
    "AC-16": (
        "REQ-03",
        "REQ-04",
        "REQ-07",
        "REQ-08a",
        "REQ-08b",
        "REQ-09",
        "REQ-10",
        "REQ-12",
    ),
    "AC-17": ("REQ-15",),
    "AC-18": ("REQ-16",),
}

# REQ-14 covers "views or changes an event record", and a report shows the whole record. Until
# report reads are logged (Part 1 Rule 7, pull request 11), REQ-14 carries one gap. The tool
# decides it from the tree: the gap disappears once this test of Rule 7 exists.
REPORT_READ_TEST = (
    "tests.reports.test_report_api::test_each_successful_report_read_appends_one_event_viewed"
)

# The manual half of an AC, and the results-table row that records it (Part 3 Rule 7).
MANUAL_HALF = {
    "AC-02": "M1",
    "AC-06": "M7",
    "AC-07": "M4",
    "AC-09": "M2",
    "AC-13": "M3",
    "AC-16": "M6",
    "AC-18": "M5",
}
# A second results row that an AC also needs, as (Criterion, Check) of that row. M2 has two
# halves, and its pass sentence needs both (docs/manual_checks_phase5.md, M2: "Pass: the AC-09
# half and the panel half both match the pass sentence in the table"). So AC-09 is complete only
# when its own row and the "M2 panels" row both pass; a fail or a missing row keeps it partial.
EXTRA_ROWS: dict[str, tuple[tuple[str, str], ...]] = {
    "AC-09": (("M2 panels", "M2, the panel half"),),
}
# Known limitations that no results row closes. An audit of main at 767d657 found each one;
# on 10 December 2026 the team decided to revoke DELETE (migration 0011) and to state the rest as
# known limitations, with no further code change before the merge into main (Part 4 decisions
# P4-31 to P4-38; docs/assurance_case.md, LIM-26 to LIM-30). Each keeps its criterion or
# requirement partial whatever the results table says. A requirement also shows the known
# limitations of its criteria. An entry is removed only in the commit that adds the evidence
# that closes it.
KNOWN_LIMITS: dict[str, tuple[str, ...]] = {
    "AC-02": (
        "a notification with no matching webhook gets no delivery and raises no alert, because "
        "alert A4 reads only PENDING delivery rows (LIM-29)",
    ),
    "AC-04": (
        "the retest at a 5 minute bound checks only the within_bound label on a latency the "
        "test sets; no test measures a delivery against that bound (LIM-28)",
        "a notification with no matching webhook gets no delivery and raises no alert, because "
        "alert A4 reads only PENDING delivery rows (LIM-29)",
    ),
    "AC-06": (
        "direct UPDATEs of event, harm_field and metric_sample rows by the application role, "
        "and of disposition rows by the database owner with the blocking trigger disabled, can "
        "pass the hash-chain check and the projection check (LIM-26, LIM-27)",
    ),
    "REQ-14": (
        "event lists and the ledger export are not logged as views; that is our position Q-4, "
        "which the other team has not agreed",
    ),
    "REQ-15": (
        "the indicator before classification is shown only by the console, its test checks "
        "source strings, and no one has observed it as a reviewer sees it (LIM-30)",
    ),
}

# A REQ with a row of its own: the row's Check cell names it.
OWN_ROW = {"REQ-06": "ANCHOR", "REQ-12": "ARTICLES", "REQ-14": "DEPLOY", "REQ-16": "BACKUP"}

CODE: dict[str, tuple[str, ...]] = {
    "AC-01": ("app/ingestion.py", "app/api/ingestion_routes.py", "tools/emit_metrics.py"),
    "AC-02": ("app/gaps.py", "app/worker.py", "app/notifications.py"),
    "AC-03": ("app/ingestion.py", "app/api/ingestion_routes.py"),
    "AC-04": ("app/notifications.py", "app/webhooks.py", "app/api/webhook_routes.py"),
    "AC-05": ("app/retention.py",),
    "AC-06": (
        "app/ledger/canonical.py",
        "app/ledger/service.py",
        "app/ledger/verify.py",
        "app/ledger_ops.py",
        "tools/verify_ledger.py",
        "tools/chain_head.py",
        "tools/m7_grants.sql",
    ),
    "AC-07": ("app/review.py", "app/evidence.py"),
    "AC-08": ("app/api/report_routes.py", "app/reports.py"),
    "AC-09": ("app/dispositions.py", "app/api/disposition_routes.py"),
    "AC-10": ("app/dispositions.py",),
    "AC-11": ("app/deadlines.py", "app/dispositions.py"),
    "AC-12": ("app/escalations.py",),
    "AC-13": (
        "app/reports.py",
        "app/report_template.py",
        "app/report_render.py",
        "app/api/report_routes.py",
        "docs/contract/phase5/report.schema.json",
    ),
    "AC-14": ("app/auth.py", "app/api/disposition_routes.py", "app/api/report_routes.py"),
    "AC-15": ("app/audit.py", "app/ledger/service.py"),
    "AC-16": ("tools/demo_phase5.py", "app/reports.py", "app/dispositions.py"),
    "AC-17": ("app/deadlines.py", "app/review.py"),
    "AC-18": (
        "app/retention.py",
        "app/personal_data.py",
        "app/api/erasure_routes.py",
        "tools/check_erasure_chain.py",
    ),
}
OWN_ROW_CODE: dict[str, tuple[str, ...]] = {
    "REQ-06": ("tools/chain_head.py", ".github/workflows/chain-head.yml"),
    "REQ-12": ("app/report_template.py", "docs/evidence/article_check.md"),
    "REQ-14": ("scripts/deploy-fly.sh", "app/audit.py", "app/api/report_routes.py"),
    "REQ-16": ("docs/operations.md",),
}

COLUMNS = ("Criterion", "Check", "Person", "Date", "Service version", "Evidence file", "Result")


@dataclass(frozen=True)
class Row:
    """One row of the results table in docs/manual_checks_phase5.md."""

    criterion: str
    check: str
    person: str
    date: str
    version: str
    evidence: str
    result: str

    def missing(self) -> list[str]:
        gaps = [
            name
            for name, value in (
                ("Person", self.person),
                ("Date", self.date),
                ("Service version", self.version),
                ("Evidence file", self.evidence),
            )
            if not value.strip()
        ]
        result = self.result.strip().lower()
        if result not in ("pass", "fail"):
            gaps.append("Result pass" if not result else f"Result {self.result.strip()}")
        return gaps

    def failure(self) -> str | None:
        """The text for a recorded Result of fail, or None. A failed check is never complete."""
        if self.result.strip().lower() != "fail":
            return None
        named = self.evidence.strip()
        where = f"in {named}" if named else "with no evidence file named"
        return f"failed, {self.check.strip()} recorded fail {where}"

    def performer_status(self) -> str:
        return BY_AGENT if self.person.strip().lower() == "ai agent" else BY_PERSON


@dataclass(frozen=True)
class Status:
    """A status of Rule 5. A recorded fail keeps the pinned value partial and is named in failed."""

    status: str
    missing: tuple[str, ...] = ()
    failed: tuple[str, ...] = ()
    known: tuple[str, ...] = ()


def results_rows(text: str) -> list[Row]:
    """The rows of the table under '## Results' (Part 3 Rule 7)."""
    start = text.index("## Results")
    rows: list[Row] = []
    header_seen = False
    for line in text[start:].splitlines()[1:]:
        if line.startswith("## "):
            break
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells[0] == "Criterion":
            header_seen = tuple(cells) == COLUMNS
            if not header_seen:
                raise ValueError(f"unexpected results table header: {cells}")
            continue
        if not header_seen or set(cells[0]) <= {"-", " "}:
            continue
        if len(cells) != len(COLUMNS):
            raise ValueError(f"results row has {len(cells)} cells: {line}")
        rows.append(Row(*cells))
    if not header_seen:
        raise ValueError("the results table was not found")
    return rows


def test_exists(node: str) -> bool:
    """Whether a test named by tools/check_acceptance.py exists in the tree."""
    module, _, name = node.partition("::")
    path = ROOT / (module.replace(".", "/") + ".py")
    if not path.is_file():
        return False
    if not name:
        return True
    return (
        re.search(rf"^\s*(async\s+)?def {re.escape(name)}\(", path.read_text("utf-8"), re.M)
        is not None
    )


def test_file(node: str) -> str:
    return node.partition("::")[0].replace(".", "/") + ".py"


def required_tests() -> dict[str, tuple[str, ...]]:
    return check_acceptance.required_criteria()


def ac_status(ac: str, rows: list[Row]) -> Status:
    known = KNOWN_LIMITS.get(ac, ())
    missing = [f"test {node}" for node in required_tests().get(ac, ()) if not test_exists(node)]
    if not required_tests().get(ac):
        missing.append("no test named in tools/check_acceptance.py")
    if missing:
        return Status(PARTIAL, tuple(missing), known=known)
    if ac not in MANUAL_HALF:
        return Status(PARTIAL, known=known) if known else Status(AUTOMATED)
    empty: list[str] = []
    failed: list[str] = []
    performers: list[str] = []
    wanted = [(ac, None, MANUAL_HALF[ac]), *((c, k, c) for c, k in EXTRA_ROWS.get(ac, ()))]
    for criterion, check, label in wanted:
        found = [
            row
            for row in rows
            if row.criterion == criterion and (check is None or row.check == check)
        ]
        if not found:
            empty.append(f"results row {criterion} {check or MANUAL_HALF[ac]}")
            continue
        row = found[0]
        gaps = row.missing()
        failure = row.failure()
        if gaps:
            empty.append(f"{label}: {', '.join(gaps)}")
        if failure:
            failed.append(failure)
        if not gaps and not failure:
            performers.append(row.performer_status())
    if empty or failed or known:
        return Status(PARTIAL, tuple(empty), tuple(failed), known)
    return Status(BY_AGENT if BY_AGENT in performers else BY_PERSON)


def own_row(req: str, rows: list[Row]) -> Row | None:
    for row in rows:
        if row.criterion == req and row.check == OWN_ROW.get(req):
            return row
    return None


def req_acs(req: str) -> list[str]:
    return [ac for ac in ACS if req in AC_TO_REQ[ac]]


def req_status(req: str, rows: list[Row]) -> Status:
    parts: list[str] = []
    missing: list[str] = []
    failed: list[str] = []
    known: list[str] = list(KNOWN_LIMITS.get(req, ()))
    for ac in req_acs(req):
        status = ac_status(ac, rows)
        parts.append(status.status)
        missing.extend(f"{ac} {item}" for item in status.missing)
        failed.extend(item for item in status.failed if item not in failed)
        known.extend(f"{ac}: {item}" for item in status.known)
    if not parts:
        missing.append("no criterion mapped")
    if req == "REQ-14" and not test_exists(REPORT_READ_TEST):
        missing.append(
            f"report-read logging: test {REPORT_READ_TEST} not in the tree "
            "(Part 1 Rule 7, pull request 11)"
        )
    if req in OWN_ROW:
        row = own_row(req, rows)
        if row is None:
            missing.append(f"results row {req} {OWN_ROW[req]}")
        else:
            failure = row.failure()
            if failure:
                failed.append(failure)
            if row.missing():
                missing.append(f"{OWN_ROW[req]}: {', '.join(row.missing())}")
            elif not failure:
                parts.append(row.performer_status())
    if missing or failed or known:
        return Status(PARTIAL, tuple(missing), tuple(failed), tuple(known))
    for wanted in (BY_AGENT, BY_PERSON):
        if wanted in parts:
            return Status(wanted)
    return Status(AUTOMATED)


def _cell(items: list[str]) -> str:
    return "<br>".join(items) if items else "none"


def _evidence(rows: list[Row], keys: list[tuple[str, str | None]]) -> list[str]:
    files: list[str] = []
    for criterion, check in keys:
        for row in rows:
            named = row.evidence.strip()
            matches = row.criterion == criterion and (check is None or row.check == check)
            if matches and named and named not in files:
                files.append(named)
    return files


def _status_text(status: Status) -> str:
    """The pinned status, then each recorded fail (starting "failed"), then each known
    limitation, then what is missing."""
    text = status.status
    if status.failed:
        text += f". {'; '.join(status.failed)}"
    if status.known:
        text += f". Known limitation: {'; '.join(status.known)}"
    if status.missing:
        text += f". Missing: {'; '.join(status.missing)}"
    return text


def build(manual_text: str | None = None) -> str:
    rows = results_rows(manual_text if manual_text is not None else MANUAL.read_text("utf-8"))
    lines = [
        "# Traceability matrix",
        "",
        NOTE,
        "",
        "Built by `tools/build_traceability.py` from the tests named in",
        "`tools/check_acceptance.py`, the results table of `docs/manual_checks_phase5.md` and the",
        "tables in the tool. Do not edit it by hand: a CI test fails when this file differs from a",
        "fresh build. Whoever records a result rebuilds it in the same commit.",
        "",
        "Statuses: complete on automated evidence; complete, performed by a person; complete,",
        "performed by an AI agent; partial. A manual half counts only with a Person, a date, a",
        "service version, an evidence file and the result pass in the results table. A check",
        "recorded as fail is never complete: its status stays partial, and the text after the",
        "status begins with failed and names the check and its evidence file.",
        "AC-09 also needs the results row M2 panels: M2 passes only when both of its halves pass.",
        "A known limitation keeps a status partial whatever the results table says. The team",
        "decided on 10 December 2026 to state these as known limitations; they are listed in",
        "`docs/assurance_case.md` (LIM-26 to LIM-30) and in `docs/phase6/part4_decisions.md`.",
        "",
        "The REQ-to-AC map is the one in `Project Requirements.docx`: each criterion's heading",
        "there names its requirements. AC-16 names eight, so those requirements also wait for M6.",
        "",
        "## Acceptance criteria",
        "",
        "| AC | REQ | Code files | Test files | Manual check | Evidence file | Status |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for ac in ACS:
        reqs = ", ".join(AC_TO_REQ[ac])
        tests = sorted({test_file(node) for node in required_tests().get(ac, ())})
        manual_cell = MANUAL_HALF.get(ac, "none (automated)")
        evidence = _evidence(rows, [(ac, None), *EXTRA_ROWS.get(ac, ())])
        lines.append(
            f"| {ac} | {reqs} | {_cell(list(CODE[ac]))} | {_cell(tests)} | "
            f"{manual_cell} | {_cell(evidence)} | {_status_text(ac_status(ac, rows))} |"
        )
    lines += [
        "",
        "## Requirements",
        "",
        "| REQ | Criteria | Code files | Test files | Manual checks | Evidence file | Status |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for req in REQS:
        acs = req_acs(req)
        code = sorted({path for ac in acs for path in CODE[ac]} | set(OWN_ROW_CODE.get(req, ())))
        tests = sorted({test_file(node) for ac in acs for node in required_tests().get(ac, ())})
        manual = [MANUAL_HALF[ac] for ac in acs if ac in MANUAL_HALF]
        keys: list[tuple[str, str | None]] = [(ac, None) for ac in acs]
        keys += [extra for ac in acs for extra in EXTRA_ROWS.get(ac, ())]
        if req in OWN_ROW:
            manual.append(OWN_ROW[req])
            keys.append((req, OWN_ROW[req]))
        lines.append(
            f"| {req} | {_cell(acs)} | {_cell(code)} | {_cell(tests)} | {_cell(manual)} | "
            f"{_cell(_evidence(rows, keys))} | {_status_text(req_status(req, rows))} |"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args not in ([], ["--check"]):
        print("usage: build_traceability.py [--check]", file=sys.stderr)
        return 2
    fresh = build()
    if args == ["--check"]:
        current = OUTPUT.read_text("utf-8") if OUTPUT.exists() else ""
        if current.replace("\r\n", "\n") != fresh:
            print("docs/traceability.md is stale: run python tools/build_traceability.py")
            return 1
        return 0
    OUTPUT.write_text(fresh, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
