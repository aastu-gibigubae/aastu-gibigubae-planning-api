"""Create domain tables and audit constraints.

Revision ID: 0003_domain_tables
Revises: 0002_user_sessions
Create Date: 2027-01-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0003_domain_tables"
down_revision: str | None = "0002_user_sessions"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")

    op.create_table(
        "executive_committees",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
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
    )

    op.create_table(
        "plans",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("unit_id", sa.Uuid(), nullable=False),
        sa.Column("plan_type", sa.String(length=16), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("period_number", sa.Integer(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=True),
        sa.Column("executive_committee_id", sa.Uuid(), nullable=True),
        sa.Column("budget_amount", sa.Numeric(precision=14, scale=2), nullable=True),
        sa.Column("funding_source", sa.String(length=16), nullable=True),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column(
            "has_been_edited",
            sa.Boolean(),
            server_default=sa.false(),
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
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("deleted_by", sa.Uuid(), nullable=True),
        sa.CheckConstraint(
            "plan_type IN ('WEEKLY', 'QUARTERLY', 'HALF_YEAR', 'ANNUAL')",
            name="ck_plans_plan_type",
        ),
        sa.CheckConstraint(
            "(plan_type = 'WEEKLY' AND status IS NULL) OR "
            "(plan_type <> 'WEEKLY' AND status IN "
            "('DRAFT', 'PENDING', 'RETURNED_FOR_CORRECTION', 'APPROVED'))",
            name="ck_plans_status",
        ),
        sa.CheckConstraint("year >= 1", name="ck_plans_year"),
        sa.CheckConstraint("start_date <= end_date", name="ck_plans_date_order"),
        sa.CheckConstraint(
            "(plan_type = 'WEEKLY' AND period_number IS NULL) OR "
            "(plan_type = 'QUARTERLY' AND period_number BETWEEN 1 AND 4) OR "
            "(plan_type = 'HALF_YEAR' AND period_number BETWEEN 1 AND 2) OR "
            "(plan_type = 'ANNUAL' AND period_number IS NULL)",
            name="ck_plans_period_number",
        ),
        sa.CheckConstraint(
            "(plan_type = 'ANNUAL' AND executive_committee_id IS NOT NULL "
            "AND budget_amount IS NOT NULL AND funding_source IS NOT NULL) OR "
            "(plan_type <> 'ANNUAL' AND executive_committee_id IS NULL "
            "AND budget_amount IS NULL AND funding_source IS NULL)",
            name="ck_plans_annual_fields",
        ),
        sa.CheckConstraint(
            "funding_source IS NULL OR funding_source IN "
            "('MEMBERS', 'SECRETARIAT', 'BOTH')",
            name="ck_plans_funding_source",
        ),
        sa.CheckConstraint(
            "budget_amount IS NULL OR budget_amount >= 0",
            name="ck_plans_budget_amount",
        ),
        sa.CheckConstraint(
            "(deleted_at IS NULL) = (deleted_by IS NULL)",
            name="ck_plans_deletion_pair",
        ),
        sa.ForeignKeyConstraint(
            ["executive_committee_id"],
            ["executive_committees.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(["unit_id"], ["organizational_units.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["deleted_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_plans_unit_id", "plans", ["unit_id"])
    op.create_index(
        "ix_plans_unit_year_type",
        "plans",
        ["unit_id", "year", "plan_type"],
    )
    op.create_index(
        "uq_plans_period",
        "plans",
        ["unit_id", "plan_type", "year", "period_number"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL AND period_number IS NOT NULL"),
    )
    op.create_index(
        "uq_plans_annual_year",
        "plans",
        ["unit_id", "year"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL AND plan_type = 'ANNUAL'"),
    )
    op.execute(
        "ALTER TABLE plans ADD CONSTRAINT ex_plans_weekly_overlap "
        "EXCLUDE USING gist ("
        "unit_id WITH =, daterange(start_date, end_date, '[]') WITH &&"
        ") WHERE (plan_type = 'WEEKLY' AND deleted_at IS NULL)"
    )

    op.create_table(
        "plan_items",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("plan_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("indicator", sa.Text(), nullable=True),
        sa.Column("completion_status", sa.String(length=32), nullable=True),
        sa.Column("completion_percentage", sa.Numeric(precision=7, scale=4), nullable=True),
        sa.Column("progress_notes", sa.Text(), nullable=True),
        sa.Column("incomplete_reason", sa.Text(), nullable=True),
        sa.Column("carried_over_from_id", sa.Uuid(), nullable=True),
        sa.Column(
            "has_been_edited",
            sa.Boolean(),
            server_default=sa.false(),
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
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("deleted_by", sa.Uuid(), nullable=True),
        sa.CheckConstraint(
            "completion_status IS NULL OR completion_status IN "
            "('COMPLETED', 'PARTIALLY_COMPLETED', 'NOT_COMPLETED')",
            name="ck_plan_items_completion_status",
        ),
        sa.CheckConstraint(
            "(completion_status IS NULL AND completion_percentage IS NULL "
            "AND incomplete_reason IS NULL) OR "
            "(completion_status = 'COMPLETED' AND completion_percentage = 100 "
            "AND incomplete_reason IS NULL) OR "
            "(completion_status = 'PARTIALLY_COMPLETED' "
            "AND completion_percentage > 0 AND completion_percentage < 100 "
            "AND incomplete_reason IS NOT NULL "
            "AND length(btrim(incomplete_reason)) > 0) OR "
            "(completion_status = 'NOT_COMPLETED' AND completion_percentage = 0 "
            "AND incomplete_reason IS NOT NULL "
            "AND length(btrim(incomplete_reason)) > 0)",
            name="ck_plan_items_result_consistency",
        ),
        sa.CheckConstraint(
            "completion_percentage IS NULL OR "
            "(completion_percentage >= 0 AND completion_percentage <= 100)",
            name="ck_plan_items_completion_percentage",
        ),
        sa.CheckConstraint(
            "carried_over_from_id IS NULL OR carried_over_from_id <> id",
            name="ck_plan_items_no_self_carry_over",
        ),
        sa.CheckConstraint(
            "(deleted_at IS NULL) = (deleted_by IS NULL)",
            name="ck_plan_items_deletion_pair",
        ),
        sa.ForeignKeyConstraint(
            ["carried_over_from_id"],
            ["plan_items.id"],
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(["plan_id"], ["plans.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["deleted_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_plan_items_plan_id", "plan_items", ["plan_id"])
    op.create_index(
        "ix_plan_items_carried_over_from_id",
        "plan_items",
        ["carried_over_from_id"],
    )

    op.create_table(
        "reports",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("unit_id", sa.Uuid(), nullable=False),
        sa.Column("report_type", sa.String(length=16), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("period_number", sa.Integer(), nullable=True),
        sa.Column("executive_summary", sa.Text(), nullable=True),
        sa.Column("not_completed_percentage", sa.Numeric(precision=7, scale=4), nullable=True),
        sa.Column("measurement_method", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=False),
        sa.Column(
            "has_been_edited",
            sa.Boolean(),
            server_default=sa.false(),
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
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("deleted_by", sa.Uuid(), nullable=True),
        sa.CheckConstraint(
            "report_type IN ('QUARTERLY', 'HALF_YEAR', 'ANNUAL')",
            name="ck_reports_report_type",
        ),
        sa.CheckConstraint(
            "status IN ('DRAFT', 'PENDING', 'RETURNED_FOR_CORRECTION', 'APPROVED')",
            name="ck_reports_status",
        ),
        sa.CheckConstraint("year >= 1", name="ck_reports_year"),
        sa.CheckConstraint("start_date <= end_date", name="ck_reports_date_order"),
        sa.CheckConstraint(
            "(report_type = 'QUARTERLY' AND period_number BETWEEN 1 AND 4) OR "
            "(report_type = 'HALF_YEAR' AND period_number BETWEEN 1 AND 2) OR "
            "(report_type = 'ANNUAL' AND period_number IS NULL)",
            name="ck_reports_period_number",
        ),
        sa.CheckConstraint(
            "(not_completed_percentage IS NULL AND measurement_method IS NULL) OR "
            "(not_completed_percentage IS NOT NULL AND measurement_method IS NOT NULL "
            "AND not_completed_percentage >= 0 AND not_completed_percentage <= 100 "
            "AND length(btrim(measurement_method)) > 0)",
            name="ck_reports_completion_assessment",
        ),
        sa.CheckConstraint(
            "(deleted_at IS NULL) = (deleted_by IS NULL)",
            name="ck_reports_deletion_pair",
        ),
        sa.ForeignKeyConstraint(["unit_id"], ["organizational_units.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["deleted_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_reports_unit_id", "reports", ["unit_id"])
    op.create_index(
        "ix_reports_unit_year_type",
        "reports",
        ["unit_id", "year", "report_type"],
    )
    op.create_index(
        "uq_reports_period",
        "reports",
        ["unit_id", "report_type", "year", "period_number"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL AND period_number IS NOT NULL"),
    )
    op.create_index(
        "uq_reports_annual_year",
        "reports",
        ["unit_id", "year"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL AND report_type = 'ANNUAL'"),
    )

    op.create_table(
        "report_items",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("report_id", sa.Uuid(), nullable=False),
        sa.Column("category", sa.String(length=32), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("completion_percentage", sa.Numeric(precision=7, scale=4), nullable=False),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("indicator", sa.Text(), nullable=True),
        sa.Column("measurement_method", sa.Text(), nullable=True),
        sa.Column(
            "has_been_edited",
            sa.Boolean(),
            server_default=sa.false(),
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
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("deleted_by", sa.Uuid(), nullable=True),
        sa.CheckConstraint(
            "category IN ('PLANNED_ACTIVITY', 'UNPLANNED_ACTIVITY', 'INDICATOR')",
            name="ck_report_items_category",
        ),
        sa.CheckConstraint(
            "status IN ('COMPLETED', 'PARTIALLY_COMPLETED', 'NOT_COMPLETED')",
            name="ck_report_items_status",
        ),
        sa.CheckConstraint(
            "(status = 'COMPLETED' AND completion_percentage = 100) OR "
            "(status = 'PARTIALLY_COMPLETED' AND completion_percentage > 0 "
            "AND completion_percentage < 100 AND reason IS NOT NULL "
            "AND length(btrim(reason)) > 0) OR "
            "(status = 'NOT_COMPLETED' AND completion_percentage = 0 "
            "AND reason IS NOT NULL AND length(btrim(reason)) > 0)",
            name="ck_report_items_result_consistency",
        ),
        sa.CheckConstraint(
            "completion_percentage >= 0 AND completion_percentage <= 100",
            name="ck_report_items_completion_percentage",
        ),
        sa.CheckConstraint(
            "(deleted_at IS NULL) = (deleted_by IS NULL)",
            name="ck_report_items_deletion_pair",
        ),
        sa.ForeignKeyConstraint(["report_id"], ["reports.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["deleted_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_report_items_report_id", "report_items", ["report_id"])

    op.create_table(
        "approval_history",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("record_type", sa.String(length=16), nullable=False),
        sa.Column("record_id", sa.Uuid(), nullable=False),
        sa.Column("action", sa.String(length=32), nullable=False),
        sa.Column("performed_by", sa.Uuid(), nullable=False),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("previous_status", sa.String(length=32), nullable=True),
        sa.Column("new_status", sa.String(length=32), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "record_type IN ('PLAN', 'REPORT')",
            name="ck_approval_history_record_type",
        ),
        sa.CheckConstraint(
            "action IN ('SUBMITTED', 'APPROVED', 'RETURNED_FOR_CORRECTION')",
            name="ck_approval_history_action",
        ),
        sa.CheckConstraint(
            "new_status IN ('DRAFT', 'PENDING', 'RETURNED_FOR_CORRECTION', 'APPROVED')",
            name="ck_approval_history_new_status",
        ),
        sa.CheckConstraint(
            "previous_status IS NULL OR previous_status IN "
            "('DRAFT', 'PENDING', 'RETURNED_FOR_CORRECTION', 'APPROVED')",
            name="ck_approval_history_previous_status",
        ),
        sa.CheckConstraint(
            "(action = 'RETURNED_FOR_CORRECTION' AND reason IS NOT NULL "
            "AND length(btrim(reason)) > 0) OR action <> 'RETURNED_FOR_CORRECTION'",
            name="ck_approval_history_return_reason",
        ),
        sa.ForeignKeyConstraint(["performed_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_approval_history_target",
        "approval_history",
        ["record_type", "record_id", "created_at"],
    )

    op.create_table(
        "deletion_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("record_type", sa.String(length=16), nullable=False),
        sa.Column("record_id", sa.Uuid(), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("deleted_by", sa.Uuid(), nullable=False),
        sa.Column(
            "deleted_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "record_type IN ('PLAN', 'ACTIVITY', 'REPORT', 'REPORT_ITEM')",
            name="ck_deletion_records_record_type",
        ),
        sa.CheckConstraint("length(btrim(reason)) > 0", name="ck_deletion_records_reason"),
        sa.ForeignKeyConstraint(["deleted_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_deletion_records_target",
        "deletion_records",
        ["record_type", "record_id"],
    )

    op.create_table(
        "record_revisions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("record_type", sa.String(length=16), nullable=False),
        sa.Column("record_id", sa.Uuid(), nullable=False),
        sa.Column("revision_number", sa.Integer(), nullable=False),
        sa.Column("edited_by", sa.Uuid(), nullable=False),
        sa.Column("edit_reason", sa.Text(), nullable=True),
        sa.Column(
            "before_data",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column(
            "after_data",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "record_type IN ('PLAN', 'ACTIVITY', 'REPORT', 'REPORT_ITEM')",
            name="ck_record_revisions_record_type",
        ),
        sa.CheckConstraint("revision_number >= 1", name="ck_record_revisions_number"),
        sa.ForeignKeyConstraint(["edited_by"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "record_type",
            "record_id",
            "revision_number",
            name="uq_record_revisions_record_number",
        ),
    )
    op.create_index(
        "ix_record_revisions_target",
        "record_revisions",
        ["record_type", "record_id"],
    )

    op.create_index("ix_activity_logs_user_id", "activity_logs", ["user_id"])
    op.create_index("ix_activity_logs_unit_id", "activity_logs", ["unit_id"])
    op.create_index(
        "ix_activity_logs_target",
        "activity_logs",
        ["record_type", "record_id"],
    )
    op.create_index("ix_activity_logs_created_at", "activity_logs", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_activity_logs_created_at", table_name="activity_logs")
    op.drop_index("ix_activity_logs_target", table_name="activity_logs")
    op.drop_index("ix_activity_logs_unit_id", table_name="activity_logs")
    op.drop_index("ix_activity_logs_user_id", table_name="activity_logs")

    op.drop_index("ix_record_revisions_target", table_name="record_revisions")
    op.drop_table("record_revisions")
    op.drop_index("ix_deletion_records_target", table_name="deletion_records")
    op.drop_table("deletion_records")
    op.drop_index("ix_approval_history_target", table_name="approval_history")
    op.drop_table("approval_history")
    op.drop_index("ix_report_items_report_id", table_name="report_items")
    op.drop_table("report_items")
    op.drop_index("uq_reports_annual_year", table_name="reports")
    op.drop_index("uq_reports_period", table_name="reports")
    op.drop_index("ix_reports_unit_year_type", table_name="reports")
    op.drop_index("ix_reports_unit_id", table_name="reports")
    op.drop_table("reports")
    op.drop_index("ix_plan_items_carried_over_from_id", table_name="plan_items")
    op.drop_index("ix_plan_items_plan_id", table_name="plan_items")
    op.drop_table("plan_items")
    op.drop_index("uq_plans_annual_year", table_name="plans")
    op.drop_index("uq_plans_period", table_name="plans")
    op.drop_index("ix_plans_unit_year_type", table_name="plans")
    op.drop_index("ix_plans_unit_id", table_name="plans")
    op.drop_table("plans")
    op.drop_table("executive_committees")
