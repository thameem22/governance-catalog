from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Domain(Base):
    """Top-level ownership boundary. Domain owners register products and assets."""

    __tablename__ = "domain"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    slug: Mapped[str] = mapped_column(String(128), nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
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

    members: Mapped[list[DomainMember]] = relationship(
        "DomainMember",
        back_populates="domain",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    data_products: Mapped[list["DataProduct"]] = relationship(  # noqa: F821
        "DataProduct",
        back_populates="domain",
        cascade="all, delete-orphan",
    )
    reference_products: Mapped[list["ReferenceProduct"]] = relationship(  # noqa: F821
        "ReferenceProduct",
        back_populates="domain",
        cascade="all, delete-orphan",
    )
    data_assets: Mapped[list["DataAsset"]] = relationship(  # noqa: F821
        "DataAsset",
        back_populates="domain",
        cascade="all, delete-orphan",
    )


class DomainMember(Base):
    __tablename__ = "domain_member"
    __table_args__ = (UniqueConstraint("domain_id", "user_sub", name="uq_domain_member"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    domain_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("domain.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_sub: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(32), nullable=False, default="steward")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    domain: Mapped[Domain] = relationship("Domain", back_populates="members")
