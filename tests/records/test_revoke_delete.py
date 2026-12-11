"""Migration 0011 (Phase 6, team decision of 10 December 2026): the application role holds no
DELETE on any table, and the normal flow still works without it.

The audit of main at 767d657 found that the application role could delete event, harm_field
and metric_sample rows. No code path deletes rows as the application role, so 0011 revokes
DELETE on the twelve tables where the role held it. UPDATE is still held on those tables; that
is a known limitation (docs/assurance_case.md, claim A3), and this file pins it so that a later
change to it is seen. Real database, fake clock, the real app."""

from typing import Any
from urllib.parse import quote

import pytest
from alembic.script import ScriptDirectory
from psycopg import errors as pg_errors
from sqlalchemy import Engine, text
from sqlalchemy.exc import ProgrammingError

from tests.api.conftest import ApiClient
from tests.conftest import alembic_config
from tests.db_helpers import bearer
from tests.records.conftest import (
    decided,
    erase,
    fetch,
    flag,
    ledger_rows,
    retain_until,
    rows,
)
from tests.worker.conftest import FakeClock

REVOKED = (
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


def _privileges(owner_engine: Engine, table: str) -> list[str]:
    return sorted(
        r["privilege_type"]
        for r in rows(
            owner_engine,
            "SELECT privilege_type FROM information_schema.role_table_grants"
            " WHERE table_name = :t AND grantee = 'monitor_app'",
            t=table,
        )
    )


def test_the_migration_revokes_exactly_the_twelve_tables() -> None:
    script = ScriptDirectory.from_config(alembic_config())
    migration = script.get_revision("0011")
    assert migration is not None
    assert migration.down_revision == "0010"
    assert sorted(migration.module.TABLES) == list(REVOKED)


def test_the_application_role_holds_delete_on_no_table(owner_engine: Engine) -> None:
    held = rows(
        owner_engine,
        "SELECT table_name FROM information_schema.role_table_grants"
        " WHERE grantee = 'monitor_app' AND privilege_type IN ('DELETE', 'TRUNCATE')",
    )
    assert held == []


@pytest.mark.parametrize("table", REVOKED)
def test_delete_as_the_application_role_is_a_permission_error(
    app_engine: Engine, owner_engine: Engine, table: str
) -> None:
    """DELETE fails even when it would match no row: the check is the privilege, not a row."""
    for statement in (f"DELETE FROM {table}", f"DELETE FROM {table} WHERE false"):
        with pytest.raises(ProgrammingError) as excinfo, app_engine.begin() as conn:
            conn.execute(text(statement))
        assert isinstance(excinfo.value.orig, pg_errors.InsufficientPrivilege), statement


@pytest.mark.parametrize("table", REVOKED)
def test_select_insert_and_update_are_still_held(owner_engine: Engine, table: str) -> None:
    """UPDATE is still held: the known limitation of claim A3, not changed by 0011."""
    assert _privileges(owner_engine, table) == ["INSERT", "SELECT", "UPDATE"]


def test_the_normal_flow_works_without_delete(
    client: ApiClient, fake_clock: FakeClock, owner_engine: Engine
) -> None:
    """Flag an event, assign and revise a disposition, read the report (Rule 7 appends one
    EVENT_VIEWED for the read), and erase the record after its retention period."""
    event_id = flag(client)
    fake_clock.advance(3600)
    harm = decided()
    harm["health_safety_harm"] = {"status": "CONFIRMED", "evidence": "Patient record delayed"}
    for tier, rationale in (("OTHER_SERIOUS", "first assessment"), ("DEATH", "revised")):
        response = client.request(
            "POST",
            f"/v1/events/{event_id}/disposition",
            headers=bearer("rev-1"),
            json={"tier": tier, "rationale": rationale, "harm_fields": harm},
        )
        assert response.status_code == 200, response.text
        fake_clock.advance(3600)
    dispositions = rows(
        owner_engine,
        "SELECT tier FROM disposition WHERE event_id = :e ORDER BY seq_in_event",
        e=event_id,
    )
    assert [d["tier"] for d in dispositions] == ["OTHER_SERIOUS", "DEATH"]

    first = fetch(client, event_id)
    assert first.status_code == 200, first.text
    before = len(ledger_rows(owner_engine))
    again = fetch(client, event_id)
    assert again.status_code == 200
    added: list[Any] = [
        (e["entry_type"], e["actor_id"], e["subject_id"]) for e in ledger_rows(owner_engine)
    ][before:]
    assert added == [("EVENT_VIEWED", "rev-1", event_id)]

    fake_clock.set(retain_until(owner_engine, event_id))
    erased = erase(client, event_id)
    assert erased.status_code == 200, erased.text
    [row] = rows(owner_engine, "SELECT erased_at FROM event WHERE event_id = :e", e=event_id)
    assert row["erased_at"] is not None
    # Nothing was deleted: the event, its harm fields and its samples are all still there.
    assert len(rows(owner_engine, "SELECT 1 FROM harm_field WHERE event_id = :e", e=event_id)) == 4
    assert rows(owner_engine, "SELECT 1 FROM metric_sample")
    verify = client.get("/v1/ledger/verify", headers=bearer("viewer-1")).json()
    assert verify["valid"] is True


class _NoSql:
    """Stands in for alembic's op: any use of the database fails the test."""

    def get_bind(self) -> Any:
        raise AssertionError("SQL ran before the role name was checked")

    def execute(self, *args: Any, **kwargs: Any) -> Any:
        raise AssertionError("SQL ran before the role name was checked")


@pytest.mark.parametrize("role", ['monitor_app"; SELECT 1; --', "Monitor_app", "a" * 64])
def test_the_role_name_is_validated_before_any_sql(
    role: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    script = ScriptDirectory.from_config(alembic_config())
    migration = script.get_revision("0011")
    assert migration is not None
    monkeypatch.setattr(migration.module, "op", _NoSql())
    monkeypatch.setenv(
        "DATABASE_URL", f"postgresql+psycopg://{quote(role, safe='')}:pw@127.0.0.1:5432/monitor"
    )
    for step in (migration.module.upgrade, migration.module.downgrade):
        with pytest.raises(RuntimeError) as raised:
            step()
        assert str(raised.value) == f"DATABASE_URL user {role!r} is not a plain lowercase role name"
