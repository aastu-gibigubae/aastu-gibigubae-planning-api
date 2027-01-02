"""Activity (plan item) model."""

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
    from app.models.plan import Plan


class Activity(Base):
    __tablename__ = "plan_items"
    __table_args__ = (
        CheckConstraint(
            "completion_status IS NULL OR completion_status IN "
            "('COMPLETED', 'PARTIALLY_COMPLETED', 'NOT_COMPLETED')",
            name="ck_plan_items_completion_status",
        ),
        CheckConstraint(
            "(completion_status IS NULL AND completion_percentage IS NULL "
            "AND incomplete_reason IS NULL) OR "
            "(completion_status = 'COMPLETED' AND completion_percentage = 100 "
            "AND incomplete_reason IS NULL) OR "
            "(completion_status = 'PARTIALLY_COMPLETED' "
            "AND completion_percentage > 0 AND completion_percentage < 100 "
            "AND incomplete_reason IS NOT NULL AND length(btrim(incomplete_reason)) > 0) OR "
            "(completion_status = 'NOT_COMPLETED' AND completion_percentage = 0 "
            "AND incomplete_reason IS NOT NULL AND length(btrim(incomplete_reason)) > 0)",
            name="ck_plan_items_result_consistency",
        ),
        CheckConstraint(
            "completion_percentage IS NULL OR "
            "(completion_percentage >= 0 AND completion_percentage <= 100)",
            name="ck_plan_items_completion_percentage",
        ),
        CheckConstraint(
            "carried_over_from_id IS NULL OR carried_over_from_id <> id",
            name="ck_plan_items_no_self_carry_over",
        ),
        CheckConstraint(
            "(deleted_at IS NULL) = (deleted_by IS NULL)",
            name="ck_plan_items_deletion_pair",
        ),
        Index("ix_plan_items_plan_id", "plan_id"),
        Index("ix_plan_items_carried_over_from_id", "carried_over_from_id"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    plan_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("plans.id", ondelete="RESTRICT"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    indicator: Mapped[str | None] = mapped_column(Text)
    completion_status: Mapped[str | None] = mapped_column(String(32))
    completion_percentage: Mapped[Decimal | None] = mapped_column(Numeric(7, 4))
    progress_notes: Mapped[str | None] = mapped_column(Text)
    incomplete_reason: Mapped[str | None] = mapped_column(Text)
    carried_over_from_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        ForeignKey("plan_items.id", ondelete="RESTRICT"),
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

    plan: Mapped[Plan] = relationship(
        "Plan",
        back_populates="activities",
        primaryjoin="Plan.id == Activity.plan_id",
        foreign_keys="Activity.plan_id",
    )
