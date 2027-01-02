"""Use clock timestamps for append-only event tables.

Revision ID: 0004_event_timestamps
Revises: 0003_domain_tables
Create Date: 2027-01-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004_event_timestamps"
down_revision: str | None = "0003_domain_tables"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

EVENT_COLUMNS = (
    ("approval_history", "created_at"),
    ("activity_logs", "created_at"),
    ("deletion_records", "deleted_at"),
    ("record_revisions", "created_at"),
)


def upgrade() -> None:
    for table, column in EVENT_COLUMNS:
        op.alter_column(
            table,
            column,
            server_default=sa.text("clock_timestamp()"),
        )


def downgrade() -> None:
    for table, column in EVENT_COLUMNS:
        op.alter_column(
            table,
            column,
            server_default=sa.text("now()"),
        )
