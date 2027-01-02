"""Soft-deletion history model."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class DeletionRecord(Base):
    __tablename__ = "deletion_records"
    __table_args__ = (
        CheckConstraint(
            "record_type IN ('PLAN', 'ACTIVITY', 'REPORT', 'REPORT_ITEM')",
            name="ck_deletion_records_record_type",
        ),
        CheckConstraint(
            "length(btrim(reason)) > 0",
            name="ck_deletion_records_reason",
        ),
        Index("ix_deletion_records_target", "record_type", "record_id"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    record_type: Mapped[str] = mapped_column(String(16), nullable=False)
    record_id: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    deleted_by: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    deleted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.clock_timestamp(),
    )
