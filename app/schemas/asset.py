from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import AssetType


class DataAssetCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=128, pattern=r"^[a-z0-9][a-z0-9_-]*$")
    name: str = Field(min_length=1, max_length=256)
    description: str | None = None
    asset_type: AssetType
    status: str = "active"
    connection_meta: dict[str, Any] | None = None


class DataAssetUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=256)
    description: str | None = None
    status: str | None = None
    connection_meta: dict[str, Any] | None = None


class DataAssetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    domain_id: str
    slug: str
    name: str
    description: str | None
    asset_type: str
    status: str
    owner_sub: str
    connection_meta: dict[str, Any] | None
    created_at: datetime
    updated_at: datetime
