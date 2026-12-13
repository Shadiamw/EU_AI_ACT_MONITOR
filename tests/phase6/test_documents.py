"""Phase 6 Part 4: the documents, the traceability matrix and the links between them.

- docs/traceability.md equals a fresh build, and every status is computed from recorded
  evidence (Rule 5).
- Every AC code in the README and the matrix is in the registry _CRITERIA of app/harness.py,
  and every REQ code is in the REQ list of tools/build_traceability.py (Part 4 tests).
- docs/contract/phase5/agreement.md quotes both appendix texts exactly (Rule 2).
- docs/assurance_case.md links only to files and tests that exist (Rule 8).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from app import harness
from tests.phase6.appendix_texts import REPLY, REQUEST
from tests.phase6.december_texts import CORRECTION, NOTIFICATION
from tools import build_traceability as bt

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
README = ROOT / "README.md"
TRACE = DOCS / "traceability.md"
AGREEMENT = DOCS / "contract" / "phase5" / "agreement.md"
A8_REQUEST = DOCS / "contract" / "phase5" / "a8_request.md"
DELTA = DOCS / "contract" / "phase5" / "delta.md"
CONTRACT = DOCS / "contract" / "pod_contract_phase5.md"
ASSURANCE = DOCS / "assurance_case.md"
ARTICLE_CHECK = DOCS / "evidence" / "article_check.md"
RUNTIME_DIFF = DOCS / "evidence" / "runtime_diff.txt"
INSTALL = DOCS / "install_and_demo.md"
REFLECTION = DOCS / "reflection_notes.md"
MODELS = DOCS / "models" / "phase5_models.md"
PART4_DECISIONS = DOCS / "phase6" / "part4_decisions.md"

IMAGE_PATHS = (
    "Dockerfile",
    "pyproject.toml",
    "alembic.ini",
    "app",
    "migrations",
    "tools",
    "tests",
    "scripts",
    "pod_spec.txt",
)
HEALTHZ_KEYS = (
    "sweeper_last_ran_seconds_ago",
    "pending_deliveries",
    "oldest_pending_delivery_seconds",
    "overdue_escalations",
    "version",
    "last_verification",
    "last_verification_age_seconds",
    "reset_count",
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    start = text.index(heading)
    following = text.find("\n## ", start + len(heading))
    return text[start : following if following != -1 else len(text)]


def squash(text: str) -> str:
    """Quote markers removed and every run of whitespace made one space."""
    unquoted = "\n".join(re.sub(r"^\s*>\s?", "", line) for line in text.splitlines())
    return re.sub(r"\s+", " ", unquoted).strip()


# The traceability matrix -----------------------------------------------------------------


def results(*rows: tuple[str, ...]) -> str:
    header = "| " + " | ".join(bt.COLUMNS) + " |\n| " + " | ".join("---" for _ in bt.COLUMNS) + " |"
    body = "\n".join("| " + " | ".join(row) + " |" for row in rows)
    return f"# Manual checks\n\n## Results\n\n{header}\n{body}\n"


def statuses(manual: str) -> dict[str, bt.Status]:
    rows = bt.results_rows(manual)
    found = {ac: bt.ac_status(ac, rows) for ac in bt.ACS}
    found.update({req: bt.req_status(req, rows) for req in bt.REQS})
    return found


def done(criterion: str, check: str, person: str = "AI agent") -> tuple[str, ...]:
    return (criterion, check, person, "2026-12-10", "abc1234", "docs/evidence/x/out.txt", "pass")


def test_the_committed_matrix_equals_a_fresh_build() -> None:
    assert read(TRACE).replace("\r\n", "\n") == bt.build(), (
        "run python tools/build_traceability.py and commit docs/traceability.md"
    )


def test_the_matrix_has_one_row_per_req_and_per_ac_and_the_required_note() -> None:
    text = read(TRACE)
    assert bt.NOTE in text
    ac_rows = re.findall(r"^\| (AC-\d\d) \|", text, re.MULTILINE)
    req_rows = re.findall(r"^\| (REQ-\d\d[ab]?) \|", text, re.MULTILINE)
    assert ac_rows == [f"AC-{n:02d}" for n in range(1, 19)]
    assert req_rows == [f"REQ-{n:02d}{s}" for n in range(1, 17) for s in _suffixes(n)]
    assert len(req_rows) == 17


def _suffixes(n: int) -> tuple[str, ...]:
    return ("a", "b") if n == 8 else ("",)


def test_every_status_is_one_of_the_four_values() -> None:
    allowed = (bt.AUTOMATED, bt.BY_PERSON, bt.BY_AGENT, bt.PARTIAL)
    for line in read(TRACE).splitlines():
        if re.match(r"^\| (AC|REQ)-", line):
            status = line.strip().strip("|").split("|")[-1].strip()
            assert status.startswith(allowed), line


def test_codes_in_the_readme_and_the_matrix_are_in_the_registries() -> None:
    text = read(README) + "\n" + read(TRACE)
    assert set(re.findall(r"\bAC-\d\d\b", text)) <= set(harness._CRITERIA)
    assert set(re.findall(r"\bREQ-\d\d[ab]?\b", text)) <= set(bt.REQS)
    assert set(bt.ACS) == set(harness._CRITERIA)
    assert set(bt.AC_TO_REQ) == set(bt.ACS)
    assert {req for reqs in bt.AC_TO_REQ.values() for req in reqs} <= set(bt.REQS)


# The map of Project Requirements.docx: each criterion's heading names its requirements.
PROJECT_REQUIREMENTS_MAP = {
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
    "AC-16": ("REQ-03", "REQ-04", "REQ-07", "REQ-08a", "REQ-08b", "REQ-09", "REQ-10", "REQ-12"),
    "AC-17": ("REQ-15",),
    "AC-18": ("REQ-16",),
}


def test_the_map_is_the_one_in_project_requirements_and_nothing_is_marked_unverified() -> None:
    text = read(TRACE)
    assert "UNVERIFIED" not in text
    assert "Project Requirements.docx" in text
    assert bt.AC_TO_REQ == PROJECT_REQUIREMENTS_MAP
    [row] = [line for line in text.splitlines() if line.startswith("| AC-16 |")]
    assert "| REQ-03, REQ-04, REQ-07, REQ-08a, REQ-08b, REQ-09, REQ-10, REQ-12 |" in row


def test_with_no_results_recorded_only_the_automated_criteria_are_complete() -> None:
    found = statuses(results())
    manual = set(bt.MANUAL_HALF)
    for ac in bt.ACS:
        expected = bt.PARTIAL if ac in manual or ac in bt.KNOWN_LIMITS else bt.AUTOMATED
        assert found[ac].status == expected, ac
    for req in ("REQ-01", "REQ-05", "REQ-11", "REQ-13"):
        assert found[req].status == bt.AUTOMATED, req
    for req in ("REQ-02", "REQ-06", "REQ-12", "REQ-14", "REQ-15", "REQ-16"):
        assert found[req].status == bt.PARTIAL, req
    # AC-16 gates every requirement it names, so each waits for M6.
    for req in bt.AC_TO_REQ["AC-16"]:
        assert found[req].status == bt.PARTIAL, req
        assert any(item.startswith("AC-16 ") and "M6" in item for item in found[req].missing), req


def test_an_automated_requirement_named_by_ac_16_is_complete_once_m6_passes() -> None:
    found = statuses(results(done("AC-16", "M6", person="Test Person")))
    for req in ("REQ-03", "REQ-08a", "REQ-09", "REQ-10"):
        assert found[req].status == bt.BY_PERSON, req
    # REQ-04 keeps the known limitations of AC-04 (decided on 10 December 2026).
    assert found["REQ-04"].status == bt.PARTIAL
    assert found["REQ-04"].missing == ()
    assert found["REQ-04"].known == tuple(f"AC-04: {item}" for item in bt.KNOWN_LIMITS["AC-04"])


def test_a_manual_half_by_an_ai_agent_is_complete_performed_by_an_ai_agent() -> None:
    found = statuses(results(done("AC-07", "M4"), done("AC-16", "M6", person="Test Person")))
    assert found["AC-07"].status == bt.BY_AGENT
    assert found["REQ-07"].status == bt.BY_AGENT


def test_a_manual_half_by_a_named_person_is_complete_performed_by_a_person() -> None:
    found = statuses(results(done("AC-18", "M5", person="Test Person")))
    assert found["AC-18"].status == bt.BY_PERSON
    # REQ-16 also needs its BACKUP row.
    assert found["REQ-16"].status == bt.PARTIAL
    assert "BACKUP" in " ".join(found["REQ-16"].missing)


@pytest.mark.parametrize(
    ("field", "name"),
    [(2, "Person"), (3, "Date"), (4, "Service version"), (5, "Evidence file"), (6, "Result")],
)
def test_a_row_missing_one_cell_is_partial_and_names_it(field: int, name: str) -> None:
    row = list(done("AC-07", "M4"))
    row[field] = ""
    found = statuses(results(tuple(row)))
    assert found["AC-07"].status == bt.PARTIAL
    assert name in " ".join(found["AC-07"].missing)


def test_a_result_that_is_neither_pass_nor_fail_is_partial_and_named() -> None:
    row = (*done("AC-07", "M4")[:6], "blocked")
    found = statuses(results(row))
    assert found["AC-07"].status == bt.PARTIAL
    assert found["AC-07"].failed == ()
    assert "Result blocked" in " ".join(found["AC-07"].missing)


def _matrix_row(matrix: str, code: str) -> str:
    [line] = [line for line in matrix.splitlines() if line.startswith(f"| {code} |")]
    return line.strip().strip("|").split("|")[-1].strip()


@pytest.mark.parametrize("person", ["AI agent", "Test Person"])
def test_a_fail_row_is_partial_and_its_text_begins_with_failed_and_names_the_file(
    tmp_path: Path, person: str
) -> None:
    # A temporary results table, never the real docs/manual_checks_phase5.md.
    table = tmp_path / "manual_checks.md"
    table.write_text(results((*done("AC-07", "M4", person=person)[:6], "fail")), "utf-8")
    text = table.read_text("utf-8")
    found = statuses(text)
    expected = "failed, M4 recorded fail in docs/evidence/x/out.txt"
    assert found["AC-07"].status == bt.PARTIAL
    assert found["AC-07"].failed == (expected,)
    assert found["AC-07"].missing == ()
    assert found["REQ-07"].status == bt.PARTIAL
    assert expected in found["REQ-07"].failed
    matrix = bt.build(text)
    assert _matrix_row(matrix, "AC-07") == f"partial. {expected}"
    assert _matrix_row(matrix, "REQ-07").startswith(f"partial. {expected}. Missing: ")


def test_a_fail_row_of_a_requirement_s_own_check_shows_on_that_requirement(
    tmp_path: Path,
) -> None:
    table = tmp_path / "manual_checks.md"
    table.write_text(results((*done("REQ-14", "DEPLOY")[:6], "FAIL")), "utf-8")
    found = statuses(table.read_text("utf-8"))
    assert found["REQ-14"].status == bt.PARTIAL
    assert "failed, DEPLOY recorded fail in docs/evidence/x/out.txt" in found["REQ-14"].failed


def test_a_fail_row_with_empty_cells_never_raises_and_names_both(tmp_path: Path) -> None:
    table = tmp_path / "manual_checks.md"
    table.write_text(results(("AC-07", "M4", "AI agent", "", "", "", "fail")), "utf-8")
    text = table.read_text("utf-8")
    found = statuses(text)
    assert found["AC-07"].status == bt.PARTIAL
    assert found["AC-07"].failed == ("failed, M4 recorded fail with no evidence file named",)
    assert "Date, Service version, Evidence file" in " ".join(found["AC-07"].missing)
    assert _matrix_row(bt.build(text), "AC-07").startswith("partial. failed, M4 recorded fail")


def test_a_partly_filled_row_is_partial_names_the_empty_cells_and_is_not_failed(
    tmp_path: Path,
) -> None:
    table = tmp_path / "manual_checks.md"
    table.write_text(results(("AC-07", "M4", "Test Person", "2026-12-10", "", "", "")), "utf-8")
    text = table.read_text("utf-8")
    found = statuses(text)
    assert found["AC-07"].status == bt.PARTIAL
    assert found["AC-07"].failed == ()
    assert found["AC-07"].missing == ("M4: Service version, Evidence file, Result pass",)
    assert _matrix_row(bt.build(text), "AC-07") == (
        "partial. Missing: M4: Service version, Evidence file, Result pass"
    )


def _with_report_read_test(monkeypatch: pytest.MonkeyPatch, present: bool) -> None:
    real = bt.test_exists
    monkeypatch.setattr(
        bt, "test_exists", lambda node: present if node == bt.REPORT_READ_TEST else real(node)
    )


def test_req_14_stays_partial_on_q4_after_its_deploy_row_passes_and_report_reads_are_logged(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _with_report_read_test(monkeypatch, present=True)
    assert statuses(results())["REQ-14"].status == bt.PARTIAL
    found = statuses(results(done("REQ-14", "DEPLOY")))
    # Q-4 is our position, not agreed: event lists and the export are not logged as views.
    assert found["REQ-14"].status == bt.PARTIAL
    assert found["REQ-14"].missing == ()
    assert found["REQ-14"].known == bt.KNOWN_LIMITS["REQ-14"]
    assert "Q-4" in bt.KNOWN_LIMITS["REQ-14"][0]
    assert found["AC-15"].status == bt.AUTOMATED


def test_req_14_keeps_a_gap_while_report_reads_are_not_logged(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _with_report_read_test(monkeypatch, present=False)
    found = statuses(results(done("REQ-14", "DEPLOY")))
    assert found["REQ-14"].status == bt.PARTIAL
    assert any(bt.REPORT_READ_TEST in item for item in found["REQ-14"].missing)
    assert found["AC-15"].status == bt.AUTOMATED


def test_the_report_read_gap_follows_the_tree() -> None:
    file, _, name = bt.REPORT_READ_TEST.partition("::")
    path = ROOT / (file.replace(".", "/") + ".py")
    assert path.is_file()
    assert bt.test_exists(bt.REPORT_READ_TEST) == _def_exists(path, name)


def test_rule_7_is_in_the_tree_and_req_14_names_the_report_route() -> None:
    assert bt.test_exists(bt.REPORT_READ_TEST)
    assert "app/api/report_routes.py" in bt.OWN_ROW_CODE["REQ-14"]
    [line] = [line for line in read(TRACE).splitlines() if line.startswith("| REQ-14 |")]
    assert "app/api/report_routes.py" in line


def test_req_12_needs_m3_m6_and_its_articles_row_and_an_ai_row_makes_it_an_ai_status() -> None:
    rows = (
        done("AC-13", "M3"),
        done("AC-16", "M6", person="Test Person"),
    )
    assert statuses(results(*rows))["REQ-12"].status == bt.PARTIAL
    found = statuses(results(*rows, done("REQ-12", "ARTICLES")))
    assert found["REQ-12"].status == bt.BY_AGENT


def test_req_06_needs_its_anchor_row_as_well_as_ac_06() -> None:
    found = statuses(results(done("AC-06", "M7", person="the deployer")))
    # The known limitation of 10 December 2026 keeps AC-06 partial after M7 passes.
    assert found["AC-06"].status == bt.PARTIAL
    assert found["AC-06"].missing == () and found["AC-06"].known == bt.KNOWN_LIMITS["AC-06"]
    assert found["REQ-06"].status == bt.PARTIAL
    found = statuses(results(done("AC-06", "M7", person="the deployer"), done("REQ-06", "ANCHOR")))
    assert found["REQ-06"].status == bt.PARTIAL
    assert found["REQ-06"].missing == ()
    assert found["REQ-06"].known == tuple(f"AC-06: {item}" for item in bt.KNOWN_LIMITS["AC-06"])


KNOWN_LIMIT_STATUSES = {
    "AC-02": ("LIM-29",),
    "AC-04": ("LIM-28", "LIM-29"),
    "AC-06": ("LIM-26", "LIM-27"),
    "REQ-14": ("Q-4",),
    "REQ-15": ("LIM-30",),
}


def test_the_known_limits_of_10_december_keep_their_statuses_partial_whatever_is_recorded() -> None:
    """Part 4 decisions of 10 December 2026: AC-04 and REQ-15 move from complete to partial;
    AC-02, AC-06 and REQ-14 keep partial with the reason named; AC-15 and AC-17 stay complete."""
    assert {
        key: tuple(sorted(set(re.findall(r"LIM-\d+|Q-4", " ".join(items)))))
        for key, items in bt.KNOWN_LIMITS.items()
    } == KNOWN_LIMIT_STATUSES
    every_row = [
        done(criterion, check)
        for criterion, check in (
            *bt.MANUAL_HALF.items(),
            *(row for rows in bt.EXTRA_ROWS.values() for row in rows),
            *((req, check) for req, check in bt.OWN_ROW.items()),
        )
    ]
    found = statuses(results(*every_row))
    for key in KNOWN_LIMIT_STATUSES:
        assert found[key].status == bt.PARTIAL, key
    for req in ("REQ-02", "REQ-04", "REQ-06"):
        assert found[req].status == bt.PARTIAL and found[req].known, req
    for ac in ("AC-15", "AC-17"):
        assert found[ac].status == bt.AUTOMATED, ac
    text = read(TRACE)
    assert "Known limitation:" in text
    for key, labels in KNOWN_LIMIT_STATUSES.items():
        [line] = [line for line in text.splitlines() if line.startswith(f"| {key} |")]
        for label in labels:
            assert label in line, (key, label)


def test_a_missing_gate_test_makes_a_criterion_partial(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bt, "test_exists", lambda node: False)
    found = statuses(results())
    assert found["AC-01"].status == bt.PARTIAL
    assert "test tests.part1.test_ingestion" in " ".join(found["AC-01"].missing)


def test_every_test_named_by_the_gate_exists() -> None:
    for ac, names in bt.required_tests().items():
        for node in names:
            assert bt.test_exists(node), f"{ac}: {node}"


def test_every_code_file_in_the_matrix_exists() -> None:
    paths = {path for files in bt.CODE.values() for path in files}
    paths |= {path for files in bt.OWN_ROW_CODE.values() for path in files}
    assert [p for p in sorted(paths) if not (ROOT / p).exists()] == []


M2_AC09 = ("AC-09", "M2, the AC-09 half")
M2_PANELS = ("M2 panels", "M2, the panel half")


def _m2(half: tuple[str, str], result: str = "pass", evidence: str = "") -> tuple[str, ...]:
    row = done(*half)
    return (*row[:5], evidence or row[5], result)


def test_ac_09_is_complete_only_when_both_halves_of_m2_pass() -> None:
    assert bt.EXTRA_ROWS["AC-09"] == (M2_PANELS,)
    found = statuses(results(_m2(M2_AC09), _m2(M2_PANELS)))
    assert found["AC-09"].status == bt.BY_AGENT
    assert found["AC-09"].missing == () and found["AC-09"].failed == ()
    found = statuses(results(_m2(M2_AC09), _m2(M2_PANELS), done("AC-16", "M6", "Test Person")))
    assert found["REQ-08b"].status == bt.BY_AGENT


def test_ac_09_stays_partial_while_the_panel_row_is_empty() -> None:
    found = statuses(results(_m2(M2_AC09), (*M2_PANELS, "", "", "", "", "")))
    assert found["AC-09"].status == bt.PARTIAL
    assert any(item.startswith("M2 panels: Person") for item in found["AC-09"].missing)
    assert found["AC-09"].failed == ()


def test_ac_09_stays_partial_when_the_panel_row_is_missing_from_the_table() -> None:
    found = statuses(results(_m2(M2_AC09)))
    assert found["AC-09"].status == bt.PARTIAL
    assert "results row M2 panels M2, the panel half" in found["AC-09"].missing
    assert any("M2 panels" in item for item in found["REQ-08b"].missing)


@pytest.mark.parametrize("person", ["AI agent", "Test Person"])
def test_a_failed_panel_half_keeps_ac_09_partial_and_names_the_fail(person: str) -> None:
    failed = _m2(M2_PANELS, "fail", "docs/evidence/x/m2/panels.txt")
    panels = (*failed[:2], person, *failed[3:])
    found = statuses(results(_m2(M2_AC09), panels))
    text = "failed, M2, the panel half recorded fail in docs/evidence/x/m2/panels.txt"
    assert found["AC-09"].status == bt.PARTIAL
    assert found["AC-09"].failed == (text,)
    assert text in found["REQ-08b"].failed
    assert bt._status_text(found["AC-09"]).startswith(f"{bt.PARTIAL}. {text}")


def test_a_passed_panel_half_alone_does_not_complete_ac_09() -> None:
    found = statuses(results((*M2_AC09, "", "", "", "", ""), _m2(M2_PANELS)))
    assert found["AC-09"].status == bt.PARTIAL
    assert any(item.startswith("M2: Person") for item in found["AC-09"].missing)


def test_the_ac_09_evidence_cell_names_the_panel_half_file_too(tmp_path: Path) -> None:
    # A temporary results table, never the real docs/manual_checks_phase5.md.
    table = results(
        _m2(M2_AC09, evidence="docs/evidence/x/m2/ac09.txt"),
        _m2(M2_PANELS, evidence="docs/evidence/x/m2/panels.txt"),
    )
    (tmp_path / "manual_checks.md").write_text(table, "utf-8")
    matrix = bt.build((tmp_path / "manual_checks.md").read_text("utf-8"))
    [line] = [line for line in matrix.splitlines() if line.startswith("| AC-09 |")]
    assert "docs/evidence/x/m2/ac09.txt<br>docs/evidence/x/m2/panels.txt" in line
    assert line.endswith(f"| {bt.BY_AGENT} |")


def test_every_evidence_file_in_the_results_table_exists() -> None:
    for row in bt.results_rows(read(DOCS / "manual_checks_phase5.md")):
        if row.evidence.strip():
            assert (ROOT / row.evidence.strip()).is_file(), row


def test_the_results_table_of_the_manual_checks_has_the_pinned_columns_and_rows() -> None:
    rows = bt.results_rows(read(DOCS / "manual_checks_phase5.md"))
    assert len(rows) == 12
    assert {row.criterion for row in rows} >= set(bt.MANUAL_HALF) | set(bt.OWN_ROW)


# The contract documents ------------------------------------------------------------------


def test_agreement_md_contains_both_appendix_texts_exactly_and_in_order() -> None:
    text = squash(read(AGREEMENT))
    position = 0
    for paragraph in (*REPLY, *REQUEST):
        wanted = re.sub(r"\s+", " ", paragraph).strip()
        found = text.find(wanted, position)
        assert found != -1, wanted[:80]
        position = found + len(wanted)


def test_agreement_md_records_who_when_and_what_was_not_supplied() -> None:
    text = squash(read(AGREEMENT))
    for fact in (
        "Aryan Dhillon",
        "Sunday 22 November 2026",
        "3:53 PM Eastern",
        "Aayush Singh, Bhanu Adaveni, Arvind Rajagopalan, Arnav Thareja and three others",
        "3:55 PM Eastern",
        "The text of that reply was **not supplied**",
        "Sender, sending time and subject line: not supplied",
        "Δ1 to Δ11",
        "A1 to A7",
        "does not cover it",
        "A8",
        "report.schema.json",
    ):
        assert squash(fact) in text, fact


def test_a8_request_md_records_the_request_what_followed_and_the_merge_rule() -> None:
    text = squash(read(A8_REQUEST))
    for fact in (
        "Aayush Singh, on **Monday 30 November 2026 at 6:29 PM Eastern time**",
        "new message",
        "not as a reply to the 22 November 2026 thread",
        "Aryan Dhillon, Ethan Bar, Shenghong Zhou and Alex Nicholas Ferreira",
        '**Subject:** "Phase 5 contract".',
        "That is not the subject that was sent",
        "contract row A8",
        "Q-4",
        "Q-5",
        "two or three time slots for the AC-16 trace",
        "190 resets",
        "22 November 2026 at 23:24 UTC",
        "23 November 2026 at 13:10 UTC",
        "**Not supplied:** the exact text as sent",
        "**No reply** from the other team by 7 December 2026",
        "Pod H contract decisions",
        "500 INTERNAL_ERROR",
        "REPORT_ASSEMBLED then EVENT_VIEWED",
        A8_KEPT,
        "the end of Wednesday 9 December 2026, Eastern time",
        "no reply by 2:12 PM Eastern",
        *A8_LIVE,
        "**Live from main.**",
        "1:03 PM Eastern time",
    ):
        assert squash(fact).lower() in text.lower(), fact
    assert A8_NOT_LIVE not in text.lower()


A8_KEPT = (
    "proposed by us, not agreed; no objection was received by the deadline; kept at the team's "
    "decision on 10 December 2026"
)
# Until 12 December 2026 every A8 passage said Rule 7 was "not live until the merge into main
# and the redeploy". Pull request 22 merged it into main on 11 December 2026, so the contract
# documents and the assurance case now state the merge (contract audit decision CA-7). The
# reflection notes and the Part 4 decisions are dated records and keep the old phrase.
A8_NOT_LIVE = "not live until the merge into main and the redeploy"
A8_LIVE = (
    "and into main on 11 December 2026 (pull request 22)",
    "live on a deployment from its first redeploy of main after that merge",
    "such as the one logged by Chain head run 18, appends nothing on a report read",
)
A8_STATUS = (A8_KEPT, *A8_LIVE)
A8_DATED_STATUS = (A8_KEPT, A8_NOT_LIVE)
A8_DATED_PASSAGES = ("reflection notes", "part4_decisions.md baseline")
A8_HELD = (
    "held until",
    "built and held",
    "phase6-part1-views",
    "unless the other team objects",
    "unless they object",
    "proposed, not yet agreed",
    "only if the other team has not objected",
    "removed by reverting commit 566a910",
)


def _a8_passages() -> dict[str, str]:
    return {
        "delta.md row A8": next(
            line for line in read(DELTA).splitlines() if line.startswith("| A8 |")
        ),
        "contract section 3": section(read(CONTRACT), "## 3. Proposed, not agreed: A8"),
        "assurance case A5": section(read(ASSURANCE), "### A5."),
        "reflection notes": next(
            line for line in read(REFLECTION).splitlines() if line.startswith("| Report reads |")
        ),
        "part4_decisions.md baseline": section(read(PART4_DECISIONS), "## Baseline"),
        "a8_request.md status": section(read(A8_REQUEST), "## Status and the merge rule"),
    }


@pytest.mark.parametrize("name", list(_a8_passages()))
def test_every_a8_passage_states_the_9_december_status(name: str) -> None:
    text = squash(_a8_passages()[name]).lower()
    dated = name in A8_DATED_PASSAGES
    for fact in A8_DATED_STATUS if dated else A8_STATUS:
        assert squash(fact).lower() in text, (name, fact)
    if not dated:
        assert A8_NOT_LIVE not in text, name


@pytest.mark.parametrize(
    "path", [DELTA, CONTRACT, ASSURANCE, REFLECTION, PART4_DECISIONS, A8_REQUEST, MODELS]
)
def test_no_document_still_says_rule_7_is_held(path: Path) -> None:
    text = squash(read(path)).lower()
    for held in A8_HELD:
        assert held not in text, (path.name, held)


def test_agreement_md_quotes_our_messages_of_7_december_exactly_and_in_order() -> None:
    text = squash(read(AGREEMENT))
    position = text.index("Our messages of 7 December 2026")
    for paragraph in (*NOTIFICATION, *CORRECTION):
        wanted = re.sub(r"\s+", " ", paragraph).strip()
        found = text.find(wanted, position)
        assert found != -1, wanted[:80]
        position = found + len(wanted)
    for fact in ("Pod H contract decisions", "Re: Pod H contract decisions", "not supplied"):
        assert fact in text, fact


def test_the_delta_status_line_says_agreed_and_has_row_a8() -> None:
    text = read(DELTA)
    first = text.split("\n## ")[0]
    assert "agreed for Δ1 to Δ11 and A1 to A7" in first
    assert f"A8 is {A8_KEPT}" in first
    assert "is not sought" in first
    assert re.search(r"^\| A8 \| Change \|", text, re.MULTILINE)
    assert "each successful read appends eventviewed" not in text.lower()
    assert "each successful read appends event_viewed for the event and the caller" in text.lower()


def test_the_consolidated_contract_starts_with_the_status_line_and_lists_a8_separately() -> None:
    text = read(CONTRACT)
    first = text.splitlines()[0]
    assert first == (
        "The other team agreed rows Δ1 to Δ11 and A1 to A7 on 22 November 2026. Row A8 is "
        f"{A8_KEPT}. Instructor sign-off of the Change rows "
        "is not sought, because the contract is an agreement between the two teams."
    )
    assert "Agreement date: 22 November 2026" in text
    assert "Contracts Schemas.docx" in text
    # Part 4 Rule 4: the base contract is merged in, its endpoints and its data schema.
    assert "not supplied" not in squash(text)
    for part in ("Cross Team Interface Contract that must be", "EVENT OBJECT", "HARM FIELD OBJECT"):
        assert part in text, part
    for example in ("EXAMPLE 1", "EXAMPLE 2", "EXAMPLE 3", "RATIONALE_REQUIRED"):
        assert example in text, example
    assert read(ROOT / "pod_spec.txt").strip() in text
    agreed, _, proposed = text.partition("## 3. Proposed, not agreed: A8")
    delta = read(DELTA)
    for row_id in [f"Δ{n}" for n in range(1, 12)] + [f"A{n}" for n in range(1, 8)]:
        [line] = re.findall(rf"^\| {row_id} \|.*$", delta, re.MULTILINE)
        # delta.md sits in phase5/, so its relative links gain that folder in the contract.
        line = line.replace("](report.schema.json)", "](phase5/report.schema.json)")
        assert line in agreed, row_id
        assert line not in proposed
    assert "| A8 |" in proposed and "| A8 |" not in agreed.split("## 2.")[1]
    assert "report.schema.json" in text


AGREED_ROWS = [f"Δ{n}" for n in range(1, 12)] + [f"A{n}" for n in range(1, 8)]
STATUS_ITEMS = [
    *(f"Row {row}" for row in AGREED_ROWS),
    "Row A8",
    "Q-4",
    "Q-5",
    "M6",
    "Instructor sign-off",
    "Pod interface routes",
]


def _contract_status() -> dict[str, tuple[str, str]]:
    text = read(CONTRACT)
    heading = "## Status as of 11 December 2026"
    assert text.index(heading) < text.index("## 1. Base contract")
    rows = [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in section(text, heading).splitlines()
        if line.startswith("| ") and not line.startswith(("| Item |", "| --- |"))
    ]
    assert [row[0] for row in rows] == STATUS_ITEMS
    return {row[0]: (row[1], row[2]) for row in rows}


def test_the_contract_status_table_has_one_row_per_item_and_each_names_an_existing_source() -> None:
    for item, (status, source) in _contract_status().items():
        assert status and source, item
        for path in re.findall(r"`([^`]+)`", source):
            assert (ROOT / path).is_file(), (item, path)


def test_the_contract_status_table_matches_the_rest_of_the_contract() -> None:
    text = read(CONTRACT)
    first = text.splitlines()[0]
    table = _contract_status()
    agreed = section(text, "## 2. Agreed changes (22 November 2026)")
    proposed = squash(section(text, "## 3. Proposed, not agreed: A8")).lower()
    positions = section(text, "## 4. Q-4 and Q-5: positions assumed by us, not agreed")
    assert "The other team agreed rows Δ1 to Δ11 and A1 to A7 on 22 November 2026." in first
    for row in AGREED_ROWS:
        assert table[f"Row {row}"][0] == "Agreed by the other team on 22 November 2026", row
        assert re.search(rf"^\| {row} \|", agreed, re.MULTILINE), row
        assert f"row {row} of `docs/contract/phase5/delta.md`" in table[f"Row {row}"][1], row
    a8 = table["Row A8"][0]
    assert a8.startswith(A8_KEPT[0].upper() + A8_KEPT[1:] + ".")
    for fact in A8_LIVE:
        assert fact in a8, fact
    assert A8_NOT_LIVE not in a8.lower()
    assert f"Row A8 is {A8_KEPT}." in first
    assert "| A8 |" in section(text, "## 3. Proposed, not agreed: A8")
    assert A8_KEPT.lower() in proposed
    for fact in A8_LIVE:
        assert squash(fact).lower() in proposed, fact
    assert A8_NOT_LIVE not in proposed
    for question in ("Q-4", "Q-5"):
        assert table[question][0] == "Position assumed by us, not agreed by the other team"
        assert question in positions, question
    assert "Both positions below are assumed by us, not agreed by the other" in squash(positions)
    assert table["M6"][0] == "Performed by a named member of our team, not the other team"
    [m6] = [
        line
        for line in read(DOCS / "manual_checks_phase5.md").splitlines()
        if line.startswith("| M6 |")
    ]
    assert "A named member of our team" in m6
    sign_off = table["Instructor sign-off"][0]
    assert sign_off == "Not sought, because the contract is an agreement between the two teams"
    assert (
        f"Instructor sign-off of the Change rows is {sign_off[0].lower()}{sign_off[1:]}." in first
    )
    for item in ("Row A8", "Q-4", "Q-5", "M6", "Instructor sign-off"):
        assert "agreed by the other team on 22 november 2026" not in table[item][0].lower()


def test_the_q4_and_q5_positions_are_stated_as_assumed_by_us_not_agreed() -> None:
    contract = squash(section(read(CONTRACT), "## 4. Q-4 and Q-5"))
    assurance = squash(read(ASSURANCE))
    for text in (contract, assurance):
        for fact in (
            "Q-4",
            "Q-5",
            "assumed by us, not agreed by the other team",
            "30 November 2026",
            "no reply by 7 December 2026",
            "after the end of Wednesday 9 December 2026, Eastern time,",
            "if the other team does not object",
            "event lists and the ledger export are not views of an event record",
            "so they stay unlogged",
            "the deadline keeps counting from the reviewer's first disposition, the assignment",
            "the detection time and the determination time side by side",
        ):
            assert fact.lower() in text.lower(), fact
    assert f"Row A8 is {A8_KEPT}" in contract


def test_every_relative_link_in_the_contract_points_at_a_file_that_exists() -> None:
    targets = re.findall(r"\]\(([^)\s]+)\)", read(CONTRACT))
    assert "phase5/report.schema.json" in targets
    for target in targets:
        if not target.startswith(("http://", "https://", "#")):
            assert (CONTRACT.parent / target.split("#")[0]).is_file(), target


def test_the_contract_does_not_claim_an_approval_that_was_not_given() -> None:
    text = squash(read(CONTRACT)).lower()
    for claim in ("instructor approved", "instructor signed", "a8 is agreed", "a8 was agreed"):
        assert claim not in text


def test_no_contract_document_calls_the_instructor_sign_off_pending() -> None:
    for path in (README, DELTA, CONTRACT, AGREEMENT, A8_REQUEST, ASSURANCE):
        text = squash(read(path)).lower()
        assert re.search(r"sign-off[^.]*\bpending\b", text) is None, path.name


def test_no_document_says_the_instructors_were_notified_outside_the_quoted_messages() -> None:
    claim = re.compile(
        r"disclosed to the instructors|notif\w* the instructors|instructors? (were|was) "
        r"(notified|told|informed)|(told|informed) the instructors"
    )
    for path in (README, ASSURANCE, REFLECTION, CONTRACT, DELTA, A8_REQUEST, AGREEMENT, INSTALL):
        own = "\n".join(
            line for line in read(path).splitlines() if not line.lstrip().startswith(">")
        )
        assert claim.search(squash(own).lower()) is None, path.name


def test_inv_8_of_the_phase_5_models_says_report_reads_are_logged() -> None:
    [row] = [line for line in read(MODELS).splitlines() if line.startswith("| INV-8 |")]
    assert "Rule 7" in row and "A8" in row
    assert "**Holds:** every successful report read appends EVENT_VIEWED for the reader" in row
    assert "`test_reading_a_stored_report_appends_one_view_per_read`" in row
    assert "`test_each_successful_report_read_appends_one_event_viewed`" in row
    assert "not yet merged" not in row


def test_every_test_cited_in_the_inv_8_row_exists_in_the_tree() -> None:
    [row] = [line for line in read(MODELS).splitlines() if line.startswith("| INV-8 |")]
    cited = re.findall(r"`(test_\w+)`", row)
    assert cited
    sources = [read(path) for path in sorted((ROOT / "tests").rglob("test_*.py"))]
    for name in cited:
        pattern = rf"^\s*(async\s+)?def {re.escape(name)}\("
        assert any(re.search(pattern, text, re.MULTILINE) for text in sources), name


# The README ------------------------------------------------------------------------------


def test_the_readme_report_rows_say_every_successful_read_is_logged() -> None:
    lines = read(README).splitlines()
    [by_event] = [line for line in lines if line.startswith("| GET /v1/events/{id}/report[")]
    [by_id] = [line for line in lines if line.startswith("| GET /v1/reports/{report_id}[")]
    assert "Every successful report request also appends EVENT_VIEWED for the reader" in by_event
    assert "Never assembles." in by_id
    assert "Every successful read also appends EVENT_VIEWED for the reader" in by_id
    assert "writes nothing" not in by_event + by_id


def test_the_readme_opening_describes_every_phase() -> None:
    opening = read(README).split("## 1. What the ledger is")[0]
    for phase in ("Phase 3", "Phase 4", "Phase 5", "Phase 6"):
        assert phase in opening, phase


def test_readme_section_9_lists_the_eight_healthz_keys() -> None:
    text = section(read(README), "## 9. Deployment")
    for key in HEALTHZ_KEYS:
        assert f"`{key}`" in text, key
    assert "eight keys" in text


def test_readme_section_17_4_states_the_contract_and_deployment_status() -> None:
    text = section(read(README), "### 17.4 Not done here")
    for fact in (
        "767d657",
        "22 November 2026",
        "Δ1 to Δ11",
        "A1 to A7",
        "A8",
        "Change rows",
        "docs/contract/pod_contract_phase5.md",
        "LIM-03",
        "advisory slot",
    ):
        assert fact in text, fact
    assert "is not written" not in text


# The evidence documents ------------------------------------------------------------------


def test_the_article_check_lists_each_item_as_matching_or_differing_with_source_and_date() -> None:
    text = read(ARTICLE_CHECK)
    assert "eur-lex.europa.eu" in text
    assert re.search(r"\*\*Read on:\*\* \d{1,2} \w+ 2026", text)
    assert "AI agent" in text
    verdicts = re.findall(r"\| (Matching|Differing)[^|]*\|\s*$", text, re.MULTILINE)
    assert len(verdicts) >= 10
    assert "Differing" in verdicts and "Matching" in verdicts
    for needle in ("Art. 3(49)(a)", "Art. 3(49)(d)", "Art. 73(2)", "Art. 73(3)", "Art. 73(4)"):
        assert needle in text, needle


def test_the_runtime_diff_lists_only_image_paths_and_marks_behaviour_changes() -> None:
    text = read(RUNTIME_DIFF)
    assert "767d657" in text
    assert "Behaviour changes:" in text
    for path in IMAGE_PATHS:
        assert path in text.split("Differences:")[0], path
    body = text.split("Differences:")[1].split("Behaviour changes:")[0]
    for line in body.splitlines():
        match = re.match(r"^([AMD])\t(\S+)\t", line)
        if match:
            top = match.group(2).split("/")[0]
            assert top in IMAGE_PATHS, line


def test_the_runtime_diff_is_final_and_names_every_behaviour_change() -> None:
    text = read(RUNTIME_DIFF)
    assert "provisional" not in text.lower()
    assert "git diff --name-status 767d657 HEAD" in text
    differences = text.split("Differences:")[1].split("Behaviour changes:")[0]
    behaviours, _, no_change = text.split("Behaviour changes:")[1].partition(
        "Changes with no change to service behaviour:"
    )
    service = ("app/", "migrations/", "Dockerfile", "pyproject.toml", "alembic.ini", "scripts/")
    for line in differences.splitlines():
        match = re.match(r"^([AMD])\t(\S+)\t", line)
        if match and match.group(2).startswith((*service, "pod_spec.txt")):
            assert match.group(2) in behaviours, line
    for fact in (
        "migrations/versions/0011_revoke_delete.py",
        "revokes DELETE from the application role",
        "app/api/report_routes.py and app/reports.py",
        "566a910",
        "Every successful report read appends EVENT_VIEWED",
        "500 INTERNAL_ERROR",
        "ledger lock until commit",
        "scripts/deploy-fly.sh, commit e7aeb96",
    ):
        assert fact in behaviours, fact
    for path in ("tools/evidence_run.py", "tools/demo_phase5.py"):
        assert path in no_change and path not in behaviours, path


def test_the_install_guide_marks_every_command_as_run_or_not_run() -> None:
    text = read(INSTALL)
    blocks = re.findall(r"```(?:sh|bash|text)?\n(.*?)```", text, re.DOTALL)
    assert blocks
    assert text.count("**Output (run") + text.count("**Not run") >= 5
    assert "docker compose up" in text and "demo_phase5.py" in text


def test_the_reflection_notes_leave_the_reflection_to_the_team() -> None:
    text = read(REFLECTION)
    assert "The team writes the reflection itself" in text
    assert "docs/reflection.md" in text
    assert "Evidently" in text and "D2" in text and "declined" in text.lower()
    assert "1 October 2026" in text and "21 November 2026" in text


# The assurance case ----------------------------------------------------------------------


def _def_exists(path: Path, name: str) -> bool:
    pattern = rf"^\s*(async\s+)?def {re.escape(name)}\("
    return re.search(pattern, read(path), re.MULTILINE) is not None


def test_every_link_in_the_assurance_case_points_at_a_file_that_exists() -> None:
    text = read(ASSURANCE)
    targets = re.findall(r"\]\(([^)\s]+)\)", text)
    assert len(targets) >= 15
    for target in targets:
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        assert (DOCS / target.split("#")[0]).resolve().exists(), target


def test_every_test_named_in_the_assurance_case_exists() -> None:
    text = read(ASSURANCE)
    named = re.findall(r"`(tests/[\w/]+\.py)(?:::(\w+))?`", text)
    assert len(named) >= 15
    for file, name in named:
        path = ROOT / file
        assert path.is_file(), file
        if name:
            assert _def_exists(path, name), f"{file}::{name}"


def test_the_assurance_case_states_what_it_must_state() -> None:
    text = squash(read(ASSURANCE))
    for fact in (
        "Article 72",
        "Article 73",
        "Article 12",
        "Article 19",
        "30 November 2026",
        "severity counts as confirmed at the reviewer's first report request",
        "Q-4",
        "M3 is performed on the stated assumption that the deadline keeps counting",
        "performed by an AI agent",
        "awaits the instructor's ruling",
        "published test keys",
        "unwrapped",
        "scripts/deploy-fly.sh",
        "iad",
        "reset-aware",
        "backup",
        "No dependency vulnerability scan",
    ):
        assert fact in text, fact


def test_every_limitation_from_lim_02_to_lim_30_is_stated() -> None:
    text = read(ASSURANCE)
    for number in range(2, 31):
        assert f"LIM-{number:02d}" in text, number
    table = text.split("## Limitations")[1]
    for number in range(26, 31):
        assert f"| LIM-{number} |" in table, number


def test_claims_a3_and_a4_state_the_known_limitation_of_10_december() -> None:
    """Part 4 decisions P4-29 to P4-31: DELETE revoked by migration 0011, the rest a known
    limitation with its future fix."""
    text = squash(read(ASSURANCE))
    a3 = text.split("### A3.")[1].split("### A4.")[0]
    a4 = text.split("### A4.")[1].split("### A5.")[0]
    for fact in (
        "The ledger is append-only and hash-chained",
        "the application role can still UPDATE them",
        "event.detected_at",
        "event.retain_until",
        "confirmed_by",
        "metric_sample",
        "This edit needs the database owner",
        "revokes DELETE",
        "known limitation, decided by the team on 10 December 2026",
        "limit the application role's UPDATE to the columns it needs",
        "widen the projection check to every disposition row and every harm field confirmation",
        "detected_at would need a ledger source",
    ):
        assert fact in a3.replace("`", ""), fact
    for fact in ("retain_until", "erasure then runs early", "DELETE is revoked by migration 0011"):
        assert fact in a4.replace("`", ""), fact
    assert "results table is empty" in text


def test_every_service_change_statement_names_migration_0011() -> None:
    """Part 4 decision P4-41: Rule 7, the deploy script, the Pod interface routes and migration
    0011 are the service changes since main; the redeploy notice names both switches (P4-42)."""
    opening = squash(read(README).split("## 1. What the ledger is")[0])
    pod = squash(read(DOCS / "phase6" / "pod_interface_decisions.md"))
    for text in (opening, pod):
        for fact in ("Rule 7", "scripts/deploy-fly.sh", "/system/v1", "migration 0011"):
            assert fact in text.replace("`", ""), fact
    operations = squash(read(DOCS / "operations.md")).replace("`", "")
    for fact in (
        "redeploy notice to the other team must give that time and name both",
        "appending EVENT_VIEWED",
        "applies migration 0011",
        "release command prepare",
    ):
        assert fact in operations, fact


def test_operations_states_the_rollback_the_rolled_back_ledger_and_the_clock_reset() -> None:
    """Part 4 decisions P4-46 to P4-48."""
    text = squash(read(DOCS / "operations.md")).replace("`", "")
    rollback = text.split("Rolling back after migration 0011.")[1].split("The whole script")[0]
    for fact in (
        "An older image cannot start against a database at 0011",
        "Can't locate revision identified by '0011'",
        'command.downgrade(_alembic_config(), "0010")',
        "DATABASE_ADMIN_URL",
        "Bhanu Adaveni",
        "Deploy the previous image",
        "only grants DELETE back",
        "It changes no data",
        "Nothing in the repository or the workflows runs a downgrade",
        "The older code accepts the EVENT_VIEWED entries",
        "report reads append nothing",
    ):
        assert fact in rollback, fact
    assert "sets the simulated clock offset to 0" in text
    assert "evidence/migration_0011/rollback_run.txt" in rollback
    assert (DOCS / "evidence" / "migration_0011" / "rollback_run.txt").is_file()


# Contract audit of 12 December 2026 (docs/phase6/contract_audit_decisions.md) -----------------

CONTRACT_AUDIT_DECISIONS = DOCS / "phase6" / "contract_audit_decisions.md"
SECTION_5 = "## 5. As-built behaviour stated by Pod H (statements, not change requests)"
SECTION_5_HEADINGS = (
    "### 5.1 Reset and setup",
    "### 5.2 Keys and roles",
    "### 5.3 Unknown paths and wrong methods (proposed, not agreed)",
    "### 5.4 Reads that append ledger entries",
    "### 5.5 Error body and codes",
    "### 5.6 Disposition request",
    "### 5.7 Ledger export",
    "### 5.8 Ingest and thresholds",
    "### 5.9 Notifications",
    "### 5.10 Time and clock",
    "### 5.11 Lock wait",
    "### 5.12 Event list",
    "### 5.13 Retention",
    "### 5.14 Row A9, additive routes stated by Pod H, not agreed",
    "### 5.15 Stated deviation: no signed chain report",
)


def test_the_contract_has_section_5_with_every_subsection_in_order() -> None:
    text = read(CONTRACT)
    assert text.index("## 4. Q-4 and Q-5") < text.index(SECTION_5)
    body = section(text, SECTION_5)
    assert (
        "These statements describe what Pod H's deployed service does. They are not agreed rows "
        "unless marked agreed. Items marked proposed need the other team's agreement."
    ) in squash(body)
    positions = [body.index(heading) for heading in SECTION_5_HEADINGS]
    assert positions == sorted(positions)


def test_section_5_marks_the_proposed_items_and_keeps_the_q4_q5_status() -> None:
    body = squash(section(read(CONTRACT), SECTION_5))
    assert "use `REVIEWER_KEY` (proposed, not agreed)" in body
    assert '`{"error_code":"NOT_FOUND","message":"resource not found"}`' in body
    assert "(Q-4, assumed by us, not agreed)" in body
    assert "(Q-5, assumed by us, not agreed)" in body
    from app.ledger.canonical import ENTRY_TYPES

    listed = body.split("The entry types are, 17 in all: ")[1].split(".")[0]
    names = [name.strip() for name in listed.replace(" and ", ", ").split(",")]
    assert len(names) == len(ENTRY_TYPES) == 17
    assert set(names) == ENTRY_TYPES


def test_the_contract_audit_decision_file_exists_and_records_the_decisions() -> None:
    text = squash(read(CONTRACT_AUDIT_DECISIONS))
    for fact in (
        "12 December 2026",
        "app/errors.py",
        "tests/api/test_errors_roles.py",
        "tests/worker/test_webhooks.py",
        "app/api/discovery_routes.py",
        "tests/api/test_discovery.py",
        "app/harness.py",
        "tests/platform5/test_harness_interface.py",
        "proposed, not agreed",
        A8_KEPT,
    ):
        assert fact in text, fact


def test_the_contract_audit_corrections_are_in_place() -> None:
    contract = squash(read(CONTRACT))
    delta = squash(read(DELTA))
    assert (
        "Where section 1 of this file and `Contracts Schemas.docx` differ, "
        "`Contracts Schemas.docx` wins"
    ) in contract
    assert "The agreed rows of section 2 amend the base contract." in contract
    for text in (contract, delta):
        assert "in `GET /v1/ledger/export` (the audit view carries no payloads)" in text
        assert "and the audit view" not in text
    assert "## Open inputs, agreed on 22 November 2026 (agreement.md)" in read(DELTA)
    assert "2026-11-04 plan" not in delta
    assert "are open (Phase 4 Q6.2)" not in delta
    schema = read(DOCS / "contract" / "phase5" / "report.schema.json")
    assert "(Phase 5 spec 3.3.1; contract row Δ1, agreed 22 November 2026)" in schema
    assert "contract change C3" not in schema
    tester = squash(read(DOCS / "tester_access.md"))
    assert "(`code` is `{covered: null, total: null, basis}`: no instrumentation)" in tester
    assert (
        "It is the Phase 3 base text; the agreed changes are in "
        "`docs/contract/pod_contract_phase5.md`."
    ) in tester
    for fact in (
        "use `REVIEWER_KEY` (proposed, not agreed)",
        "**Unknown paths and wrong methods (proposed, not agreed).**",
        "were not updated for Phase 6",
        "No signed chain report is produced.",
        "the viewer key on T-03 to T-05, the ingest key on T-06 and the reviewer key on T-07",
    ):
        assert fact in tester, fact
    part1 = squash(read(DOCS / "part1_api.md"))
    assert "report REVIEWER only (Δ2)" in part1
    assert "report REVIEWER or VIEWER" not in part1


# Documentation sync after the Phase 6 final models ----------------------------------------

M7_GRANTS = ROOT / "tools" / "m7_grants.sql"


def test_the_readme_points_at_the_phase_6_models() -> None:
    [row] = [line for line in read(README).splitlines() if line.startswith("| Models, ")]
    assert "`docs/models/phase6_models.md`" in row
    assert "phase5_models.md" not in row
    assert (DOCS / "models" / "phase6_models.md").is_file()


def test_the_operations_note_is_phase_6_and_points_at_the_monitoring_model() -> None:
    text = read(DOCS / "operations.md")
    assert text.splitlines()[0] == "# Operations note (Phase 6)"
    health = section(text, "## 3. Health signals")
    assert "The full list of metrics is" in health.split("**`GET /healthz`**")[0]
    assert "docs/models/phase6_monitoring_model.md" in health
    assert (DOCS / "models" / "phase6_monitoring_model.md").is_file()


def test_lim_31_and_lim_32_are_stated_and_lim_26_names_the_thirteen_tables() -> None:
    table = read(ASSURANCE).split("## Limitations")[1]
    for number in (31, 32):
        assert f"| LIM-{number} |" in table, number
    [lim26] = [line for line in table.splitlines() if line.startswith("| LIM-26 |")]
    assert "UPDATE on 13 tables, including `record_key`" in lim26


def test_m7_grants_lists_the_thirteen_mutable_tables() -> None:
    text = read(M7_GRANTS)
    third = text.split("table_name IN (")[-1].split(")")[0]
    tables = re.findall(r"'([a-z_]+)'", third)
    assert len(tables) == 13, tables
    assert "record_key" in tables
    assert "the thirteen mutable tables" in text
    assert "twelve mutable tables" not in text
