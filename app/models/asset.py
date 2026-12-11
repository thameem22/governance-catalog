from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from app.database import Base


# JSON works on SQLite tests; JSONB preferred on Postgres via dialect.
JsonType = JSON().with_variant(JSONB(), "postgresql")


class DataAsset(Base):
    """Physical data asset registered by a domain owner.

    asset_type examples: postgres, api, file, s3, kafka, warehouse, lake.
    connection_meta holds non-secret connection descriptors (host, db, schema,
    endpoint URL template, etc.). Secrets stay outside this catalog.
    """

    __tablename__ = "data_asset"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    domain_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("domain.id", ondelete="CASCADE"), nullable=False, index=True
    )
    slug: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    asset_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="active")
    owner_sub: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    connection_meta: Mapped[dict[str, Any] | None] = mapped_column(JsonType, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    domain: Mapped["Domain"] = relationship("Domain", back_populates="data_assets")  # noqa: F821
