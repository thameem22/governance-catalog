from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.product import DataProduct, ReferenceProduct


class Dataset(Base):
    """Logical dataset registered under a data product or reference product.

    Governance fields (is_private / visibility) follow the FairDataHive pattern:
    private datasets require an explicit grant or accepted access request.
    """

    __tablename__ = "dataset"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    domain_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("domain.id", ondelete="CASCADE"), nullable=False, index=True
    )
    data_product_id: Mapped[str | None] = mapped_column(
        String(64),
        ForeignKey("data_product.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    reference_product_id: Mapped[str | None] = mapped_column(
        String(64),
        ForeignKey("reference_product.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    slug: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="draft")

    is_private: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    owner_sub: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    license_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    theme: Mapped[str | None] = mapped_column(String(128), nullable=True)
    tags: Mapped[str | None] = mapped_column(Text, nullable=True)  # comma-separated

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    data_product: Mapped[DataProduct | None] = relationship(
        "DataProduct", back_populates="datasets", foreign_keys=[data_product_id]
    )
    reference_product: Mapped[ReferenceProduct | None] = relationship(
        "ReferenceProduct", back_populates="datasets", foreign_keys=[reference_product_id]
    )
