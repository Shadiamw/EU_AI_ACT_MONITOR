"""Compare the Phase 6 models in docs/models with the implementation (Task 2 of the final models).

Run from the repository root, with the project installed (`pip install -e '.[dev]'`):

    python docs/models/consistency/check_models.py <check>

Checks: routes, schema-dump, schema, enums, invariants, architecture, deployment, security,
monitoring. `schema-dump`, `schema`, `security` and `monitoring` read a database migrated to
head 0011: the owner connection from DATABASE_ADMIN_URL and the application role from
DATABASE_URL, the same two variables the CI workflow sets. No value of either is printed.

Every check prints one line per item it compares and ends with `RESULT <check>: OK` or
`RESULT <check>: N mismatch(es)`; it exits 1 when there is a mismatch. The README beside this file
lists the exact command for each output file.
"""

from __future__ import annotations

import ast
import os
import re
import sys
from collections.abc import Callable, Iterable
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MODELS = ROOT / "docs" / "models"
sys.path.insert(0, str(ROOT))
os.environ.setdefault("ENVIRONMENT", "test")

ROLE_WORDS = ("SYSTEM", "REVIEWER", "VIEWER")


class Report:
    def __init__(self, name: str) -> None:
        self.name = name
        self.mismatches = 0

    def ok(self, text: str) -> None:
        print(f"ok        {text}")

    def bad(self, text: str) -> None:
        self.mismatches += 1
        print(f"MISMATCH  {text}")

    def same(self, label: str, model: object, code: object) -> None:
        if model == code:
            self.ok(f"{label}: {model}")
        else:
            self.bad(f"{label}: model {model} != implementation {code}")

    def finish(self) -> int:
        if self.mismatches:
            print(f"RESULT {self.name}: {self.mismatches} mismatch(es)")
            return 1
        print(f"RESULT {self.name}: OK")
        return 0


# Markdown helpers -------------------------------------------------------------------------


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def section(text: str, heading: str) -> str:
    start = text.index(heading)
    following = text.find("\n## ", start + len(heading))
    return text[start : following if following != -1 else len(text)]


def table_rows(text: str) -> list[list[str]]:
    """The body rows of the first Markdown table in text, cells stripped; `\\|` is a pipe."""
    rows: list[list[str]] = []
    started = False
    for line in text.splitlines():
        if not line.startswith("|"):
            if started:
                break
            continue
        started = True
        cells = [
            cell.strip().replace("\0", "|")
            for cell in line.replace("\\|", "\0").strip().strip("|").split("|")
        ]
        if all(set(cell) <= set("-: ") for cell in cells):
            continue
        rows.append(cells)
    return rows[1:]  # without the header row


def ticked(cell: str) -> list[str]:
    return re.findall(r"`([^`]+)`", cell)


def words(cell: str, allowed: Iterable[str]) -> set[str]:
    return {word for word in allowed if re.search(rf"\b{word}\b", cell)}


# routes -----------------------------------------------------------------------------------


def _template(path: str) -> str:
    return re.sub(r"\{[a-z_]+\}", "{id}", path.split("?", 1)[0])


def check_routes() -> int:
    from app.main import create_app
    from tests.acceptance.test_ac14_role_matrix import ROUTES
    from tests.platform5.test_route_inventory import EXEMPT

    report = Report("routes")
    app = create_app()
    implemented = {
        (method.upper(), path)
        for path, operations in app.openapi()["paths"].items()
        for method in operations
    }
    implemented.add(("GET", "/ui/"))  # the StaticFiles mount, which has no OpenAPI path
    text = read(MODELS / "phase6_interface_model.md")
    rows = table_rows(section(text, "## 2. Route table"))
    model: dict[tuple[str, str], list[str]] = {}
    for row in rows:
        method, path = ticked(row[0])[0].split(" ", 1)
        model[(method, path)] = row
    for key in sorted(implemented | set(model)):
        if key in implemented and key in model:
            report.ok(f"route {key[0]} {key[1]} in the app and in the model")
        elif key in implemented:
            report.bad(f"route {key[0]} {key[1]} is served but missing from the model")
        else:
            report.bad(f"route {key[0]} {key[1]} is in the model but not served")

    by_template = {(m, _template(p)): row for (m, p), row in model.items()}
    for route in ROUTES:
        method, path = route.name.split(" ", 1)
        row = by_template.get((method, _template(path)))
        if row is None:
            report.bad(f"role matrix route {route.name} has no model row")
            continue
        report.same(
            f"roles of {route.name}",
            sorted(words(row[1], ROLE_WORDS)),
            sorted(role.upper() for role in route.allowed),
        )
        for role, status in route.allowed.items():
            if re.search(rf"\b{status}\b", row[2]):
                report.ok(f"{route.name}: the matrix's {status} for {role} is listed")
            else:
                report.bad(f"{route.name}: the matrix expects {status} for {role}; not listed")
    for method, path in EXEMPT:
        row = by_template.get((method, _template(path)))
        if row is None or "no key" not in row[1]:
            report.bad(f"exempt route {method} {path} is not 'no key' in the model")
        else:
            report.ok(f"exempt route {method} {path} needs no key in the model")

    source = "\n".join(read(path) for path in sorted((ROOT / "app").rglob("*.py")))
    in_code = set(re.findall(r"\(\s*[0-9]{3},\s*\"([A-Z][A-Z_]+)\"", source))
    in_code |= set(re.findall(r"\"error_code\": \"([A-Z][A-Z_]+)\"", source))
    listed = set(ticked(section(text, "## 4. Error shapes").split("Error codes used", 1)[1]))
    for code in sorted(in_code | listed):
        if code in in_code and code in listed:
            report.ok(f"error code {code} in the code and in the model")
        elif code in in_code:
            report.bad(f"error code {code} is in the code but not in the model")
        else:
            report.bad(f"error code {code} is in the model but not in the code")
    return report.finish()


# schema -----------------------------------------------------------------------------------

CATALOG = {
    "columns": (
        "SELECT table_name, column_name, data_type, is_nullable FROM information_schema.columns"
        " WHERE table_schema = 'public' AND table_name <> 'alembic_version'"
        " ORDER BY table_name, ordinal_position"
    ),
    "constraints": (
        "SELECT c.relname, con.conname, pg_get_constraintdef(con.oid) FROM pg_constraint con"
        " JOIN pg_class c ON c.oid = con.conrelid JOIN pg_namespace n ON n.oid = c.relnamespace"
        " WHERE n.nspname = 'public' AND c.relname <> 'alembic_version' ORDER BY 1, 2"
    ),
    "indexes": (
        "SELECT tablename, indexname, indexdef FROM pg_indexes WHERE schemaname = 'public'"
        " AND tablename <> 'alembic_version' ORDER BY 1, 2"
    ),
    "triggers": (
        "SELECT c.relname, t.tgname, pg_get_triggerdef(t.oid) FROM pg_trigger t"
        " JOIN pg_class c ON c.oid = t.tgrelid JOIN pg_namespace n ON n.oid = c.relnamespace"
        " WHERE NOT t.tgisinternal AND n.nspname = 'public' ORDER BY 1, 2"
    ),
    "grants": (
        "SELECT table_name, string_agg(privilege_type, ', ' ORDER BY privilege_type)"
        " FROM information_schema.role_table_grants WHERE grantee = :role"
        " AND table_schema = 'public' GROUP BY table_name ORDER BY 1"
    ),
    "head": "SELECT version_num FROM alembic_version",
}


def _app_role() -> str:
    from sqlalchemy.engine import make_url

    from app.config import database_url

    return str(make_url(database_url()).username)


def _catalog() -> dict[str, list[tuple[str, ...]]]:
    from sqlalchemy import create_engine, text

    from app.config import database_admin_url

    engine = create_engine(database_admin_url())
    found: dict[str, list[tuple[str, ...]]] = {}
    with engine.connect() as conn:
        for name, sql in CATALOG.items():
            params = {"role": _app_role()} if name == "grants" else {}
            found[name] = [tuple(str(v) for v in row) for row in conn.execute(text(sql), params)]
    engine.dispose()
    return found


def schema_dump() -> int:
    catalog = _catalog()
    print(f"# Catalog at alembic head {catalog['head'][0][0]}; application role {_app_role()}")
    for name in ("columns", "constraints", "indexes", "triggers", "grants"):
        print(f"\n## {name}")
        for row in catalog[name]:
            print(" | ".join(row))
    return 0


def check_schema() -> int:
    report = Report("schema")
    catalog = _catalog()
    report.same("alembic head", "0011", catalog["head"][0][0])
    columns: dict[str, list[str]] = {}
    for table, column, *_ in catalog["columns"]:
        columns.setdefault(table, []).append(column)
    names: dict[str, set[str]] = {}
    for table, name, *_ in catalog["constraints"] + catalog["indexes"]:
        names.setdefault(table, set()).add(name)
    triggers: dict[str, set[str]] = {}
    for table, name, _ in catalog["triggers"]:
        triggers.setdefault(table, set()).add(name)
    grants = {table: privileges for table, privileges in catalog["grants"]}

    rows = table_rows(section(read(MODELS / "phase6_data_model.md"), "## 1. Tables"))
    model = {ticked(row[0])[0]: row for row in rows}
    report.same("tables", sorted(model), sorted(columns))
    for table in sorted(set(model) & set(columns)):
        row = model[table]
        report.same(f"{table} columns", ticked(row[2]), columns[table])
        report.same(
            f"{table} keys, constraints, indexes", sorted(ticked(row[3])), sorted(names[table])
        )
        report.same(f"{table} triggers", sorted(ticked(row[4])), sorted(triggers.get(table, set())))
        report.same(f"{table} application role grants", row[5], grants.get(table, "none"))
    return report.finish()


# enums ------------------------------------------------------------------------------------


def _literal(path: Path, name: str) -> tuple[str, ...]:
    for node in ast.walk(ast.parse(read(path))):
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == name for target in node.targets
        ):
            value = ast.literal_eval(node.value)
            return tuple(str(v) for v in value)
    raise LookupError(f"{name} not found in {path}")


def check_enums() -> int:
    import inspect

    from app import deadlines, escalations, events, ledger_ops, notifications, review, webhooks
    from app.ledger import canonical

    report = Report("enums")
    migrations = ROOT / "migrations" / "versions"
    reports_source = read(ROOT / "app" / "reports.py")
    head_source = inspect.getsource(ledger_ops._head_check)
    code: dict[str, list[str]] = {
        "Event state": list(events.STATES),
        "Event type": list(events.TYPES),
        "Tier": list(deadlines.TIERS),
        "Tier days": [f"{tier}={days}" for tier, days in deadlines.TIER_DAYS.items()],
        "Harm field status": list(review.STATUSES),
        "Escalation status": list(_literal(migrations / "0007_escalations.py", "STATUSES")),
        "Delivery status": list(
            _literal(migrations / "0004_notifications.py", "DELIVERY_STATUSES")
        ),
        "Notification type": list(webhooks.NOTIFICATION_TYPES),
        "Retry delays (s)": [str(s) for s in notifications.RETRY_DELAYS_SECONDS],
        "Report status": [
            value
            for pair in re.findall(r"\"([A-Z_]+)\" if current else \"([A-Z_]+)\"", reports_source)
            for value in pair
        ],
        "Report kind": re.findall(
            r"^(?:SERIOUS_INCIDENT|NOT_SERIOUS_CLOSURE) = \"([A-Z_]+)\"",
            reports_source,
            re.MULTILINE,
        ),
        "Verification trigger": list(ledger_ops.TRIGGERS),
        "Head check": sorted(set(re.findall(r"\"([A-Z_]+)\"", head_source))),
        "Ledger entry type": sorted(canonical.ENTRY_TYPES),
        "Projected entry types": list(ledger_ops.PROJECTED_TYPES),
    }
    rows = table_rows(section(read(MODELS / "phase6_behaviour_models.md"), "## 7. Enumerations"))
    model = {row[0]: [v.strip() for v in row[1].split(",")] for row in rows}
    report.same("enumerations listed", sorted(model), sorted(code))
    for name in sorted(set(model) & set(code)):
        report.same(name, sorted(model[name]), sorted(code[name]))

    # The worked deadline example of behaviour 2 (contract example 2).
    anchor = datetime(2026, 9, 27, 10, 12, tzinfo=UTC)
    deadline = deadlines.compute(anchor, "OTHER_SERIOUS", deadlines.CALENDAR_DAYS)
    assert deadline is not None
    report.same("deadline of example 2", "2026-10-12T10:12", deadline.strftime("%Y-%m-%dT%H:%M"))
    expected = {50: "2026-10-04T22:12", 80: "2026-10-09T10:12", 100: "2026-10-12T10:12"}
    for pct, instant in expected.items():
        report.same(
            f"{pct} percent reminder of example 2",
            instant,
            escalations.instant(anchor, deadline, pct).strftime("%Y-%m-%dT%H:%M"),
        )
    return report.finish()


# invariants and every test named in the models ---------------------------------------------


def _test_index() -> dict[str, list[str]]:
    index: dict[str, list[str]] = {}
    for path in sorted((ROOT / "tests").rglob("test_*.py")):
        for name in re.findall(r"^\s*(?:async\s+)?def (test_\w+)\(", read(path), re.MULTILINE):
            index.setdefault(name, []).append(str(path.relative_to(ROOT)))
    return index


def check_invariants() -> int:
    report = Report("invariants")
    index = _test_index()
    text = read(MODELS / "phase6_invariants_and_examples.md")
    rows = table_rows(section(text, "## 1. Model 4: invariants"))
    numbers = [row[0].split(" ")[0] for row in rows]
    report.same("invariant rows", numbers, [f"INV-{n}" for n in range(1, 17)])
    for row in rows:
        tests = [name for name in ticked(row[3]) if name.startswith("test_")]
        if not tests:
            report.bad(f"{row[0]}: no test named")
        for name in tests:
            if name in index:
                report.ok(f"{row[0]}: {name} in {', '.join(index[name])}")
            else:
                report.bad(f"{row[0]}: {name} does not exist in tests/")
    for path in sorted(MODELS.glob("phase6_*.md")):
        for name in sorted(set(re.findall(r"`(test_\w+)`", read(path)))):
            if name not in index:
                report.bad(f"{path.name} names {name}, which does not exist in tests/")
    report.ok("every test named in a phase6_*.md file was looked up")
    return report.finish()


# architecture -----------------------------------------------------------------------------


def _module(path: Path) -> str:
    parts = list(path.relative_to(ROOT).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _imports(path: Path) -> set[str]:
    found: set[str] = set()
    for node in ast.walk(ast.parse(read(path))):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("app"):
            if node.module in ("app", "app.api"):
                found |= {f"{node.module}.{alias.name}" for alias in node.names}
            else:
                found.add(node.module)
        elif isinstance(node, ast.Import):
            found |= {alias.name for alias in node.names if alias.name.startswith("app")}
    return found


def check_architecture() -> int:
    report = Report("architecture")
    text = read(MODELS / "phase6_architecture_model.md")
    component_of: dict[str, str] = {}
    for row in table_rows(section(text, "## 2. Module map")):
        for module in ticked(row[1]):
            component_of[module] = row[0]
    modules = {_module(path): path for path in sorted((ROOT / "app").rglob("*.py"))}
    report.same("modules mapped", sorted(component_of), sorted(modules))
    edges: set[tuple[str, str]] = set()
    for module, path in modules.items():
        source = component_of.get(module)
        for target_module in _imports(path):
            target = component_of.get(target_module)
            if source and target and source != target and "Shared" not in (source, target):
                edges.add((source, target))
    model: set[tuple[str, str]] = set()
    for row in table_rows(section(text, "## 3. Dependencies")):
        for target in (t.strip() for t in row[1].split(",")):
            if target and target != "none":
                model.add((row[0], target))
    for edge in sorted(edges | model):
        if edge in edges and edge in model:
            report.ok(f"{edge[0]} -> {edge[1]}")
        elif edge in edges:
            report.bad(f"{edge[0]} -> {edge[1]} is imported but missing from the model")
        else:
            report.bad(f"{edge[0]} -> {edge[1]} is in the model but not imported")
    return report.finish()


# deployment -------------------------------------------------------------------------------


def _squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _quoted_facts(path: Path, heading: str) -> int:
    report = Report(heading.split(" ", 2)[-1].lower())
    for row in table_rows(section(read(path), heading)):
        claim, file_cell, quote_cell = row[0], row[1], row[2]
        target = ROOT / ticked(file_cell)[0]
        quotes = ticked(quote_cell)
        if not target.is_file():
            report.bad(f"{claim}: {target.relative_to(ROOT)} does not exist")
            continue
        body = _squash(read(target))
        for quote in quotes:
            if _squash(quote) in body:
                report.ok(f"{claim}: {target.relative_to(ROOT)} says `{quote}`")
            else:
                report.bad(f"{claim}: {target.relative_to(ROOT)} does not say `{quote}`")
    return report.finish()


def check_deployment() -> int:
    return _quoted_facts(MODELS / "phase6_deployment_model.md", "## 6. Facts checked")


# security ---------------------------------------------------------------------------------


def _m7_statements() -> list[str]:
    lines = [
        line
        for line in read(ROOT / "tools" / "m7_grants.sql").splitlines()
        if not line.lstrip().startswith("--")
    ]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


def check_security() -> int:
    from sqlalchemy import create_engine, text

    from app.config import database_url
    from tests.acceptance.test_ac14_role_matrix import ROUTES

    report = Report("security")
    model_text = read(MODELS / "phase6_security_model.md")
    matrix: dict[tuple[str, str], set[str]] = {}
    for row in table_rows(section(model_text, "## 4. Authorisation matrix")):
        for route_text in ticked(row[0]):
            if " " in route_text:  # "METHOD /path"; bare harness paths are listed, not compared
                method, path = route_text.split(" ", 1)
                matrix[(method, path)] = words(row[1], ROLE_WORDS)
    for route in ROUTES:
        method, path = route.name.split(" ", 1)
        found = [roles for (m, p), roles in matrix.items() if m == method and _template(p) == path]
        report.same(
            f"authorisation of {route.name}",
            sorted(found[0]) if found else None,
            sorted(role.upper() for role in route.allowed),
        )

    print("\n# tools/m7_grants.sql as the application role (DATABASE_URL)")
    engine = create_engine(database_url())
    grants: dict[str, set[str]] = {}
    triggers: set[str] = set()
    with engine.connect() as conn:
        for statement in _m7_statements():
            result = conn.execute(text(statement))
            columns = list(result.keys())
            print(" | ".join(columns))
            for row in result:
                print(" | ".join(str(v) for v in row))
                if columns == ["table_name", "privilege_type"]:
                    grants.setdefault(str(row[0]), set()).add(str(row[1]))
                if columns[:2] == ["table_name", "trigger_name"]:
                    triggers.add(str(row[0]))
            print()
    engine.dispose()
    model_grants = {
        ticked(row[0])[0]: {p.strip() for p in row[1].split(",")}
        for row in table_rows(section(model_text, "## 5. Grants of the application role"))
    }
    for table in sorted(set(grants) | set(model_grants)):
        report.same(
            f"grants on {table}",
            sorted(model_grants.get(table, set())),
            sorted(grants.get(table, set())),
        )
    report.same(
        "insert-only tables with the blocking trigger",
        sorted(t for t, p in model_grants.items() if p == {"INSERT", "SELECT"}),
        sorted(triggers),
    )

    print("\n# test-mode gate: every test and harness route with ENVIRONMENT=production")
    _test_mode_gate(report)
    facts = _quoted_facts(MODELS / "phase6_security_model.md", "## 11. Facts checked")
    return report.finish() | facts


GATED = (
    ("GET", "/v1/test/clock"),
    ("POST", "/v1/test/clock/advance"),
    ("POST", "/v1/test/reset"),
    ("GET", "/v1/test/suite"),
    ("POST", "/v1/test/suite"),
    ("GET", "/system/test"),
    ("POST", "/system/test"),
    ("POST", "/system/test/setup"),
    ("GET", "/system/test/report?session_id=x"),
    ("GET", "/tester/test"),
    ("POST", "/tester/test"),
    ("POST", "/tester/test/setup"),
    ("POST", "/tester/test/run"),
    ("GET", "/tester/test/report?session_id=x"),
)


def _test_mode_gate(report: Report) -> None:
    """Call each gated route in-process, without a key, outside test mode: 404 expected before
    any key check or any database access."""
    from fastapi.testclient import TestClient

    from app.main import create_app

    saved = {name: os.environ.get(name) for name in ("ENVIRONMENT", "LOG_LEVEL")}
    os.environ["ENVIRONMENT"] = "production"
    os.environ["LOG_LEVEL"] = "WARNING"  # keep the request log lines out of the output
    try:
        client = TestClient(create_app())
        for method, path in GATED:
            status = client.request(method, path, json={}).status_code
            report.same(f"{method} {path} outside test mode", 404, status)
    finally:
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


# monitoring -------------------------------------------------------------------------------


def _flatten(body: dict[str, object]) -> list[str]:
    """Top-level keys, and `parent.child` for a nested object other than last_verification."""
    names: list[str] = []
    for key, value in body.items():
        if isinstance(value, dict) and key not in ("last_verification", "by_state"):
            names += [f"{key}.{name}" for name in _flatten(value)]
        else:
            names.append(key)
    return names


def check_monitoring() -> int:
    import inspect
    import logging

    from fastapi.testclient import TestClient
    from sqlalchemy.orm import Session

    from app import db, observability, ops
    from app.main import create_app

    report = Report("monitoring")
    text_ = read(MODELS / "phase6_monitoring_model.md")
    os.environ["LOG_LEVEL"] = "WARNING"
    logging.getLogger("api").setLevel(logging.WARNING)

    health = TestClient(create_app()).get("/healthz")
    model_health = [ticked(row[0])[0] for row in table_rows(section(text_, "## 2. `/healthz`"))]
    report.same("/healthz fields, in order", model_health, list(health.json()))

    with Session(db.get_engine()) as session:
        dashboard = ops.dashboard(session)
        session.rollback()
    model_dash = [ticked(row[0])[0] for row in table_rows(section(text_, "## 3. Dashboard"))]
    report.same("dashboard fields, in order", model_dash, _flatten(dashboard))
    summary = re.findall(r'"([a-z_]+)": ', inspect.getsource(ops._run_summary))
    last_row = next(
        row
        for row in table_rows(section(text_, "## 3. Dashboard"))
        if "ledger.last_verification`" in row[0]
    )
    report.same("ledger.last_verification keys", sorted(ticked(last_row[1])), sorted(set(summary)))

    alerts = re.findall(r'_alert\(\s*"(A\d)",\s*"([a-z]+)"', read(ROOT / "app" / "ops.py"))
    model_alerts = [(row[0], row[1]) for row in table_rows(section(text_, "## 4. Alert rules"))]
    report.same("alert codes and severities", sorted(model_alerts), sorted(set(alerts)))

    counters = [
        observability.SAMPLES_ACCEPTED,
        observability.DUPLICATES,
        observability.BREACHES,
        observability.SERIES_JOINS,
        "4xx:<error_code>",
    ]
    model_counters = [ticked(row[0])[0] for row in table_rows(section(text_, "## 6. Counters"))]
    report.same("counters", model_counters, counters)
    return report.finish()


CHECKS: dict[str, Callable[[], int]] = {
    "routes": check_routes,
    "schema-dump": schema_dump,
    "schema": check_schema,
    "enums": check_enums,
    "invariants": check_invariants,
    "architecture": check_architecture,
    "deployment": check_deployment,
    "security": check_security,
    "monitoring": check_monitoring,
}


def main(argv: list[str]) -> int:
    if len(argv) != 1 or argv[0] not in CHECKS:
        print(f"usage: check_models.py {{{','.join(CHECKS)}}}", file=sys.stderr)
        return 2
    return CHECKS[argv[0]]()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
