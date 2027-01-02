"""Create permission foundation tables.

Revision ID: 0001_permission_foundation
Revises:
Create Date: 2027-01-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001_permission_foundation"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("sso_user_id", sa.String(length=255), nullable=False),
        sa.Column("student_id", sa.String(length=64), nullable=True),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("first_name", sa.String(length=255), nullable=True),
        sa.Column("father_name", sa.String(length=255), nullable=True),
        sa.Column("grandfather_name", sa.String(length=255), nullable=True),
        sa.Column("phone_number", sa.String(length=64), nullable=True),
        sa.Column("department_name", sa.String(length=255), nullable=True),
        sa.Column("sub_department_name", sa.String(length=255), nullable=True),
        sa.Column(
            "is_admin",
            sa.Boolean(),
            server_default=sa.false(),
            nullable=False,
        ),
        sa.Column(
            "is_active",
            sa.Boolean(),
            server_default=sa.true(),
            nullable=False,
        ),
        sa.Column("last_sign_in_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_sso_sync_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("sso_user_id", name="uq_users_sso_user_id"),
    )
    op.create_table(
        "organizational_units",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("sso_name", sa.String(length=255), nullable=True),
        sa.Column(
            "is_active",
            sa.Boolean(),
            server_default=sa.true(),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code", name="uq_organizational_units_code"),
    )
    op.create_table(
        "user_permissions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("unit_id", sa.Uuid(), nullable=True),
        sa.Column("permission_code", sa.String(length=32), nullable=False),
        sa.Column("granted_by", sa.Uuid(), nullable=False),
        sa.Column(
            "granted_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_by", sa.Uuid(), nullable=True),
        sa.CheckConstraint(
            "permission_code IN ('READ', 'WRITE', 'APPROVE_PLANS', "
            "'APPROVE_REPORTS', 'ASSIGN_PERMISSIONS', 'UNIT_ALL', 'GLOBAL_ALL')",
            name="ck_user_permissions_permission_code",
        ),
        sa.CheckConstraint(
            "(permission_code = 'GLOBAL_ALL' AND unit_id IS NULL) OR "
            "(permission_code <> 'GLOBAL_ALL' AND unit_id IS NOT NULL)",
            name="ck_user_permissions_scope",
        ),
        sa.CheckConstraint(
            "user_id <> granted_by",
            name="ck_user_permissions_no_self_grant",
        ),
        sa.CheckConstraint(
            "revoked_by IS NULL OR revoked_by <> user_id",
            name="ck_user_permissions_no_self_revoke",
        ),
        sa.CheckConstraint(
            "(revoked_at IS NULL) = (revoked_by IS NULL)",
            name="ck_user_permissions_revocation_pair",
        ),
        sa.ForeignKeyConstraint(["granted_by"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["revoked_by"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["unit_id"], ["organizational_units.id"], ondelete="RESTRICT"
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "uq_user_permissions_active_global",
        "user_permissions",
        ["user_id", "permission_code"],
        unique=True,
        postgresql_where=sa.text("unit_id IS NULL AND revoked_at IS NULL"),
    )
    op.create_index(
        "uq_user_permissions_active_unit",
        "user_permissions",
        ["user_id", "unit_id", "permission_code"],
        unique=True,
        postgresql_where=sa.text("unit_id IS NOT NULL AND revoked_at IS NULL"),
    )
    op.create_index(
        "ix_user_permissions_unit_id",
        "user_permissions",
        ["unit_id"],
    )
    op.create_table(
        "activity_logs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("action", sa.String(length=64), nullable=False),
        sa.Column("record_type", sa.String(length=32), nullable=True),
        sa.Column("record_id", sa.Uuid(), nullable=True),
        sa.Column("unit_id", sa.Uuid(), nullable=True),
        sa.Column("details", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["unit_id"], ["organizational_units.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("activity_logs")
    op.drop_index("ix_user_permissions_unit_id", table_name="user_permissions")
    op.drop_index(
        "uq_user_permissions_active_unit",
        table_name="user_permissions",
    )
    op.drop_index(
        "uq_user_permissions_active_global",
        table_name="user_permissions",
    )
    op.drop_table("user_permissions")
    op.drop_table("organizational_units")
    op.drop_table("users")
