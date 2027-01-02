"""Append-only approval history model."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ApprovalHistory(Base):
    __tablename__ = "approval_history"
    __table_args__ = (
        CheckConstraint(
            "record_type IN ('PLAN', 'REPORT')",
            name="ck_approval_history_record_type",
        ),
        CheckConstraint(
            "action IN ('SUBMITTED', 'APPROVED', 'RETURNED_FOR_CORRECTION')",
            name="ck_approval_history_action",
        ),
        CheckConstraint(
            "new_status IN ('DRAFT', 'PENDING', 'RETURNED_FOR_CORRECTION', 'APPROVED')",
            name="ck_approval_history_new_status",
        ),
        CheckConstraint(
            "previous_status IS NULL OR previous_status IN "
            "('DRAFT', 'PENDING', 'RETURNED_FOR_CORRECTION', 'APPROVED')",
            name="ck_approval_history_previous_status",
        ),
        CheckConstraint(
            "(action = 'RETURNED_FOR_CORRECTION' AND reason IS NOT NULL "
            "AND length(btrim(reason)) > 0) OR action <> 'RETURNED_FOR_CORRECTION'",
            name="ck_approval_history_return_reason",
        ),
        Index("ix_approval_history_target", "record_type", "record_id", "created_at"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    record_type: Mapped[str] = mapped_column(String(16), nullable=False)
    record_id: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    action: Mapped[str] = mapped_column(String(32), nullable=False)
    performed_by: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    reason: Mapped[str | None] = mapped_column(Text)
    previous_status: Mapped[str | None] = mapped_column(String(32))
    new_status: Mapped[str] = mapped_column(String(32), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.clock_timestamp(),
    )
