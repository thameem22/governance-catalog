from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import ProductStatus


class DataProductCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=128, pattern=r"^[a-z0-9][a-z0-9_-]*$")
    name: str = Field(min_length=1, max_length=256)
    description: str | None = None
    status: ProductStatus = "draft"


class DataProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=256)
    description: str | None = None
    status: ProductStatus | None = None


class DataProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    domain_id: str
    slug: str
    name: str
    description: str | None
    status: str
    owner_sub: str
    created_at: datetime
    updated_at: datetime


class ReferenceProductCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=128, pattern=r"^[a-z0-9][a-z0-9_-]*$")
    name: str = Field(min_length=1, max_length=256)
    description: str | None = None
    status: ProductStatus = "draft"


class ReferenceProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=256)
    description: str | None = None
    status: ProductStatus | None = None


class ReferenceProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    domain_id: str
    slug: str
    name: str
    description: str | None
    status: str
    owner_sub: str
    created_at: datetime
    updated_at: datetime
