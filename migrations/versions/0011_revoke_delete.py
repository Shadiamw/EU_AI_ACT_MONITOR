"""Revoke DELETE from the application role (Phase 6, team decision of 10 December 2026).

Phase 6 Part 4. An audit of main at 767d657 found that the application role could delete rows
that the API and the reports read (event, harm_field, metric_sample) without any check seeing
it. No code path deletes rows as the application role: the only DELETE and TRUNCATE
statements in app, tools and tests run as the owner (platform.reset, platform.set_offset_seconds,
the seed in tools/seed_part1.py, and the test cleanups). So DELETE is revoked on every table
where the application role held it:

- 0001: monitored_system, sweeper_heartbeat, api_key, threshold_version;
- 0003: metric_sample, breach_series, event, harm_field;
- 0004: webhook, notification, notification_delivery;
- 0007: escalation.

SELECT, INSERT and UPDATE stay as they are. Limiting UPDATE is not part of this migration; it
is a known limitation (docs/assurance_case.md, claim A3). Nothing else changes. The downgrade
grants DELETE back on the same twelve tables, which is exactly what the upgrade removed.

Revision ID: 0011
Revises: 0010
"""

import re
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.engine import make_url

from app.config import database_url

revision: str = "0011"
down_revision: str | None = "0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TABLES = (
    "monitored_system",
    "sweeper_heartbeat",
    "api_key",
    "threshold_version",
    "metric_sample",
    "breach_series",
    "event",
    "harm_field",
    "webhook",
    "notification",
    "notification_delivery",
    "escalation",
)

_ROLE_NAME = re.compile(r"^[a-z_][a-z0-9_]{0,62}$")


def _app_role() -> str:
    role = make_url(database_url()).username
    if role is None or not _ROLE_NAME.match(role):
        raise RuntimeError(f"DATABASE_URL user {role!r} is not a plain lowercase role name")
    owner = op.get_bind().execute(sa.text("SELECT current_user")).scalar_one()
    if role == owner:
        raise RuntimeError("DATABASE_URL must use the application role, not the owner role")
    return role


def upgrade() -> None:
    app_role = _app_role()
    for table in TABLES:
        op.execute(f'REVOKE DELETE ON TABLE {table} FROM "{app_role}"')


def downgrade() -> None:
    app_role = _app_role()
    for table in TABLES:
        op.execute(f'GRANT DELETE ON TABLE {table} TO "{app_role}"')
