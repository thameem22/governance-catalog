from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.common import DatasetStatus


class DatasetCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=128, pattern=r"^[a-z0-9][a-z0-9_-]*$")
    title: str = Field(min_length=1, max_length=512)
    description: str | None = None
    status: DatasetStatus = "draft"
    is_private: bool = True
    license_id: str | None = None
    theme: str | None = None
    tags: list[str] | None = None
    data_product_id: str | None = None
    reference_product_id: str | None = None

    @model_validator(mode="after")
    def _one_parent(self) -> DatasetCreate:
        if bool(self.data_product_id) == bool(self.reference_product_id):
            raise ValueError(
                "Exactly one of data_product_id or reference_product_id is required."
            )
        return self


class DatasetUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=512)
    description: str | None = None
    status: DatasetStatus | None = None
    is_private: bool | None = None
    license_id: str | None = None
    theme: str | None = None
    tags: list[str] | None = None


class DatasetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    domain_id: str
    data_product_id: str | None
    reference_product_id: str | None
    slug: str
    title: str
    description: str | None
    status: str
    is_private: bool
    owner_sub: str
    license_id: str | None
    theme: str | None
    tags: list[str] | None = None
    created_at: datetime
    updated_at: datetime
