from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import ComponentRole


class ComponentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=256)
    description: str | None = None
    component_role: ComponentRole = "output"
    dataset_id: str | None = None
    data_asset_id: str | None = None
    sort_order: int = 0


class ComponentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=256)
    description: str | None = None
    component_role: ComponentRole | None = None
    dataset_id: str | None = None
    data_asset_id: str | None = None
    sort_order: int | None = None


class ComponentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    data_product_id: str
    name: str
    description: str | None
    component_role: str
    dataset_id: str | None
    data_asset_id: str | None
    sort_order: int
    created_at: datetime
