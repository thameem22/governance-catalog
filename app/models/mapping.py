from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class LogicalPhysicalMapping(Base):
    """Maps a logical catalog object (dataset / field path) to a physical asset location.

    Example:
      logical_type=dataset, logical_id=<dataset>, logical_path=customer.id
      -> asset_type=postgres, physical_path=public.dim_customer.customer_id
    """

    __tablename__ = "logical_physical_mapping"
    __table_args__ = (
        UniqueConstraint(
            "domain_id",
            "logical_type",
            "logical_id",
            "logical_path",
            "data_asset_id",
            "physical_path",
            name="uq_logical_physical",
        ),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    domain_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("domain.id", ondelete="CASCADE"), nullable=False, index=True
    )
    logical_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    logical_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    logical_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    data_asset_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("data_asset.id", ondelete="CASCADE"), nullable=False, index=True
    )
    physical_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    mapping_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[str] = mapped_column(String(128), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
