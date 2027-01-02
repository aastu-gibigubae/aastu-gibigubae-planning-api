"""Report model."""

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
    Text,
    Uuid,
    false,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.report_item import ReportItem


class Report(Base):
    __tablename__ = "reports"
    __table_args__ = (
        CheckConstraint(
            "report_type IN ('QUARTERLY', 'HALF_YEAR', 'ANNUAL')",
            name="ck_reports_report_type",
        ),
        CheckConstraint(
            "status IN ('DRAFT', 'PENDING', 'RETURNED_FOR_CORRECTION', 'APPROVED')",
            name="ck_reports_status",
        ),
        CheckConstraint("year >= 1", name="ck_reports_year"),
        CheckConstraint("start_date <= end_date", name="ck_reports_date_order"),
        CheckConstraint(
            "(report_type = 'QUARTERLY' AND period_number BETWEEN 1 AND 4) OR "
            "(report_type = 'HALF_YEAR' AND period_number BETWEEN 1 AND 2) OR "
            "(report_type = 'ANNUAL' AND period_number IS NULL)",
            name="ck_reports_period_number",
        ),
        CheckConstraint(
            "(not_completed_percentage IS NULL AND measurement_method IS NULL) OR "
            "(not_completed_percentage IS NOT NULL AND measurement_method IS NOT NULL "
            "AND not_completed_percentage >= 0 AND not_completed_percentage <= 100 "
            "AND length(btrim(measurement_method)) > 0)",
            name="ck_reports_completion_assessment",
        ),
        CheckConstraint(
            "(deleted_at IS NULL) = (deleted_by IS NULL)",
            name="ck_reports_deletion_pair",
        ),
        Index("ix_reports_unit_id", "unit_id"),
        Index("ix_reports_unit_year_type", "unit_id", "year", "report_type"),
        Index(
            "uq_reports_period",
            "unit_id",
            "report_type",
            "year",
            "period_number",
            unique=True,
            postgresql_where=text("deleted_at IS NULL AND period_number IS NOT NULL"),
        ),
        Index(
            "uq_reports_annual_year",
            "unit_id",
            "year",
            unique=True,
            postgresql_where=text("deleted_at IS NULL AND report_type = 'ANNUAL'"),
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    unit_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("organizational_units.id", ondelete="RESTRICT"),
        nullable=False,
    )
    report_type: Mapped[str] = mapped_column(String(16), nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    period_number: Mapped[int | None] = mapped_column(Integer)
    executive_summary: Mapped[str | None] = mapped_column(Text)
    not_completed_percentage: Mapped[Decimal | None] = mapped_column(Numeric(7, 4))
    measurement_method: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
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

    items: Mapped[list[ReportItem]] = relationship(
        "ReportItem",
        back_populates="report",
        primaryjoin="Report.id == ReportItem.report_id",
        order_by="ReportItem.created_at",
        lazy="selectin",
    )
