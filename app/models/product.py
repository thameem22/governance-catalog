from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.component import DataProductComponent
    from app.models.dataset import Dataset
    from app.models.domain import Domain


class DataProduct(Base):
    """Business-facing data product owned by a domain."""

    __tablename__ = "data_product"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    domain_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("domain.id", ondelete="CASCADE"), nullable=False, index=True
    )
    slug: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="draft")
    owner_sub: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    domain: Mapped[Domain] = relationship("Domain", back_populates="data_products")
    datasets: Mapped[list[Dataset]] = relationship(
        "Dataset",
        back_populates="data_product",
        cascade="all, delete-orphan",
        foreign_keys="Dataset.data_product_id",
    )
    components: Mapped[list[DataProductComponent]] = relationship(
        "DataProductComponent",
        back_populates="data_product",
        cascade="all, delete-orphan",
    )


class ReferenceProduct(Base):
    """Shared reference / master-style product within a domain."""

    __tablename__ = "reference_product"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    domain_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("domain.id", ondelete="CASCADE"), nullable=False, index=True
    )
    slug: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="draft")
    owner_sub: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    domain: Mapped[Domain] = relationship("Domain", back_populates="reference_products")
    datasets: Mapped[list[Dataset]] = relationship(
        "Dataset",
        back_populates="reference_product",
        cascade="all, delete-orphan",
        foreign_keys="Dataset.reference_product_id",
    )
