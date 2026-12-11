from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import AccessStatusLiteral


class AccessRequestCreate(BaseModel):
    dataset_id: str
    message: str | None = Field(default=None, max_length=1024)


class AccessRequestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_id: str
    requester_sub: str
    owner_sub: str
    status: AccessStatusLiteral
    message: str | None
    created_at: datetime
    resolved_at: datetime | None
    expires_at: datetime


class AccessStatus(BaseModel):
    dataset_id: str
    is_private: bool
    has_access: bool
    is_owner: bool
    pending_request_id: int | None = None


class GrantCreate(BaseModel):
    grantee_sub: str = Field(min_length=1, max_length=128)


class GrantRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_id: str
    grantee_sub: str
    granted_by: str
    source: str
    created_at: datetime
