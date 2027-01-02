"""Report item model."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    Uuid,
    false,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.report import Report


class ReportItem(Base):
    __tablename__ = "report_items"
    __table_args__ = (
        CheckConstraint(
            "category IN ('PLANNED_ACTIVITY', 'UNPLANNED_ACTIVITY', 'INDICATOR')",
            name="ck_report_items_category",
        ),
        CheckConstraint(
            "status IN ('COMPLETED', 'PARTIALLY_COMPLETED', 'NOT_COMPLETED')",
            name="ck_report_items_status",
        ),
        CheckConstraint(
            "(status = 'COMPLETED' AND completion_percentage = 100) OR "
            "(status = 'PARTIALLY_COMPLETED' AND completion_percentage > 0 "
            "AND completion_percentage < 100 AND reason IS NOT NULL "
            "AND length(btrim(reason)) > 0) OR "
            "(status = 'NOT_COMPLETED' AND completion_percentage = 0 "
            "AND reason IS NOT NULL AND length(btrim(reason)) > 0)",
            name="ck_report_items_result_consistency",
        ),
        CheckConstraint(
            "completion_percentage >= 0 AND completion_percentage <= 100",
            name="ck_report_items_completion_percentage",
        ),
        CheckConstraint(
            "(deleted_at IS NULL) = (deleted_by IS NULL)",
            name="ck_report_items_deletion_pair",
        ),
        Index("ix_report_items_report_id", "report_id"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    report_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("reports.id", ondelete="RESTRICT"),
        nullable=False,
    )
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(32), nullable=False)
    completion_percentage: Mapped[Decimal] = mapped_column(Numeric(7, 4), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    indicator: Mapped[str | None] = mapped_column(Text)
    measurement_method: Mapped[str | None] = mapped_column(Text)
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

    report: Mapped[Report] = relationship(
        "Report",
        back_populates="items",
        primaryjoin="Report.id == ReportItem.report_id",
        foreign_keys="ReportItem.report_id",
    )
