"""Plan model."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Uuid,
    false,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ExcludeConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.activity import Activity


class Plan(Base):
    __tablename__ = "plans"
    __table_args__ = (
        CheckConstraint(
            "plan_type IN ('WEEKLY', 'QUARTERLY', 'HALF_YEAR', 'ANNUAL')",
            name="ck_plans_plan_type",
        ),
        CheckConstraint(
            "(plan_type = 'WEEKLY' AND status IS NULL) OR "
            "(plan_type <> 'WEEKLY' AND status IN "
            "('DRAFT', 'PENDING', 'RETURNED_FOR_CORRECTION', 'APPROVED'))",
            name="ck_plans_status",
        ),
        CheckConstraint("year >= 1", name="ck_plans_year"),
        CheckConstraint("start_date <= end_date", name="ck_plans_date_order"),
        CheckConstraint(
            "(plan_type = 'WEEKLY' AND period_number IS NULL) OR "
            "(plan_type = 'QUARTERLY' AND period_number BETWEEN 1 AND 4) OR "
            "(plan_type = 'HALF_YEAR' AND period_number BETWEEN 1 AND 2) OR "
            "(plan_type = 'ANNUAL' AND period_number IS NULL)",
            name="ck_plans_period_number",
        ),
        CheckConstraint(
            "(plan_type = 'ANNUAL' AND executive_committee_id IS NOT NULL "
            "AND budget_amount IS NOT NULL AND funding_source IS NOT NULL) OR "
            "(plan_type <> 'ANNUAL' AND executive_committee_id IS NULL "
            "AND budget_amount IS NULL AND funding_source IS NULL)",
            name="ck_plans_annual_fields",
        ),
        CheckConstraint(
            "funding_source IS NULL OR funding_source IN ('MEMBERS', 'SECRETARIAT', 'BOTH')",
            name="ck_plans_funding_source",
        ),
        CheckConstraint(
            "budget_amount IS NULL OR budget_amount >= 0",
            name="ck_plans_budget_amount",
        ),
        CheckConstraint(
            "(deleted_at IS NULL) = (deleted_by IS NULL)",
            name="ck_plans_deletion_pair",
        ),
        Index("ix_plans_unit_id", "unit_id"),
        Index("ix_plans_unit_year_type", "unit_id", "year", "plan_type"),
        Index(
            "uq_plans_period",
            "unit_id",
            "plan_type",
            "year",
            "period_number",
            unique=True,
            postgresql_where=text("deleted_at IS NULL AND period_number IS NOT NULL"),
        ),
        Index(
            "uq_plans_annual_year",
            "unit_id",
            "year",
            unique=True,
            postgresql_where=text("deleted_at IS NULL AND plan_type = 'ANNUAL'"),
        ),
        ExcludeConstraint(
            ("unit_id", "="),
            (text("daterange(start_date, end_date, '[]')"), "&&"),
            name="ex_plans_weekly_overlap",
            where=text("plan_type = 'WEEKLY' AND deleted_at IS NULL"),
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    unit_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("organizational_units.id", ondelete="RESTRICT"),
        nullable=False,
    )
    plan_type: Mapped[str] = mapped_column(String(16), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    period_number: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[str | None] = mapped_column(String(32))
    executive_committee_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        ForeignKey("executive_committees.id", ondelete="RESTRICT"),
    )
    budget_amount: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    funding_source: Mapped[str | None] = mapped_column(String(16))
    created_by: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    has_been_edited: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    deleted_by: Mapped[UUID | None] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="RESTRICT"),
    )

    activities: Mapped[list[Activity]] = relationship(
        "Activity",
        back_populates="plan",
        primaryjoin="Plan.id == Activity.plan_id",
        order_by="Activity.created_at",
        lazy="selectin",
    )
