from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import LogicalType


class MappingCreate(BaseModel):
    logical_type: LogicalType
    logical_id: str = Field(min_length=1, max_length=64)
    logical_path: str | None = Field(default=None, max_length=512)
    data_asset_id: str
    physical_path: str = Field(min_length=1, max_length=1024)
    mapping_notes: str | None = None


class MappingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    domain_id: str
    logical_type: str
    logical_id: str
    logical_path: str | None
    data_asset_id: str
    physical_path: str
    mapping_notes: str | None
    created_by: str
    created_at: datetime
