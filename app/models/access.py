from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class DatasetGrant(Base):
    """Explicit grant that a user may view/use a private dataset.

    Prefer a grants table over stuffing large user lists onto the dataset row
    (FairDataHive used access_rights arrays; this scales better for many users).
    """

    __tablename__ = "dataset_grant"
    __table_args__ = (
        UniqueConstraint("dataset_id", "grantee_sub", name="uq_dataset_grantee"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    dataset_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("dataset.id", ondelete="CASCADE"), nullable=False, index=True
    )
    grantee_sub: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    granted_by: Mapped[str] = mapped_column(String(128), nullable=False)
    source: Mapped[str] = mapped_column(String(32), nullable=False, default="manual")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class AccessRequest(Base):
    """Request/accept workflow for private datasets (adapted from FairDataHive)."""

    __tablename__ = "access_request"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    dataset_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("dataset.id", ondelete="CASCADE"), nullable=False, index=True
    )
    requester_sub: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    owner_sub: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="pending", index=True
    )
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
