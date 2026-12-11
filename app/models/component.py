from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.product import DataProduct


class DataProductComponent(Base):
    """Composition unit of a data product (input, output, transform, quality, etc.)."""

    __tablename__ = "data_product_component"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    data_product_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("data_product.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    component_role: Mapped[str] = mapped_column(String(64), nullable=False, default="output")
    # Optional links into logical / physical layers
    dataset_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("dataset.id", ondelete="SET NULL"), nullable=True, index=True
    )
    data_asset_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("data_asset.id", ondelete="SET NULL"), nullable=True, index=True
    )
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    data_product: Mapped[DataProduct] = relationship(
        "DataProduct", back_populates="components"
    )
