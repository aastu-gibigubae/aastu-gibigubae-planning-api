"""Record revision history model."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class RecordRevision(Base):
    __tablename__ = "record_revisions"
    __table_args__ = (
        CheckConstraint(
            "record_type IN ('PLAN', 'ACTIVITY', 'REPORT', 'REPORT_ITEM')",
            name="ck_record_revisions_record_type",
        ),
        CheckConstraint("revision_number >= 1", name="ck_record_revisions_number"),
        UniqueConstraint(
            "record_type",
            "record_id",
            "revision_number",
            name="uq_record_revisions_record_number",
        ),
        Index("ix_record_revisions_target", "record_type", "record_id"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    record_type: Mapped[str] = mapped_column(String(16), nullable=False)
    record_id: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    revision_number: Mapped[int] = mapped_column(Integer, nullable=False)
    edited_by: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    edit_reason: Mapped[str | None] = mapped_column(Text)
    before_data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    after_data: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.clock_timestamp(),
    )
