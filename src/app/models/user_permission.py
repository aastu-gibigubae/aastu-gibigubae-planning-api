"""Local user permission grant model.

Grants are historical: revocation sets ``revoked_at``/``revoked_by`` instead of
deleting the row.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    Uuid,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

PERMISSION_VALUES = (
    "READ",
    "WRITE",
    "APPROVE_PLANS",
    "APPROVE_REPORTS",
    "ASSIGN_PERMISSIONS",
    "UNIT_ALL",
    "GLOBAL_ALL",
)


class UserPermission(Base):
    __tablename__ = "user_permissions"
    __table_args__ = (
        CheckConstraint(
            "permission_code IN ('READ', 'WRITE', 'APPROVE_PLANS', "
            "'APPROVE_REPORTS', 'ASSIGN_PERMISSIONS', 'UNIT_ALL', 'GLOBAL_ALL')",
            name="ck_user_permissions_permission_code",
        ),
        CheckConstraint(
            "(permission_code = 'GLOBAL_ALL' AND unit_id IS NULL) OR "
            "(permission_code <> 'GLOBAL_ALL' AND unit_id IS NOT NULL)",
            name="ck_user_permissions_scope",
        ),
        CheckConstraint(
            "user_id <> granted_by",
            name="ck_user_permissions_no_self_grant",
        ),
        CheckConstraint(
            "revoked_by IS NULL OR revoked_by <> user_id",
            name="ck_user_permissions_no_self_revoke",
        ),
        CheckConstraint(
            "(revoked_at IS NULL) = (revoked_by IS NULL)",
            name="ck_user_permissions_revocation_pair",
        ),
        Index(
            "uq_user_permissions_active_global",
            "user_id",
            "permission_code",
            unique=True,
            postgresql_where=text("unit_id IS NULL AND revoked_at IS NULL"),
        ),
        Index(
            "uq_user_permissions_active_unit",
            "user_id",
            "unit_id",
            "permission_code",
            unique=True,
            postgresql_where=text("unit_id IS NOT NULL AND revoked_at IS NULL"),
        ),
        Index("ix_user_permissions_unit_id", "unit_id"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    unit_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        ForeignKey("organizational_units.id", ondelete="RESTRICT"),
    )
    permission_code: Mapped[str] = mapped_column(String(32), nullable=False)
    granted_by: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    granted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_by: Mapped[UUID | None] = mapped_column(
        Uuid,
        ForeignKey("users.id", ondelete="RESTRICT"),
    )
