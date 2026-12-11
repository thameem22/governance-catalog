from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import MemberRole


class DomainCreate(BaseModel):
    slug: str = Field(min_length=2, max_length=128, pattern=r"^[a-z0-9][a-z0-9_-]*$")
    name: str = Field(min_length=1, max_length=256)
    description: str | None = None


class DomainUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=256)
    description: str | None = None


class DomainMemberCreate(BaseModel):
    user_sub: str = Field(min_length=1, max_length=128)
    role: MemberRole = "steward"


class DomainMemberRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    domain_id: str
    user_sub: str
    role: str
    created_at: datetime


class DomainRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    slug: str
    name: str
    description: str | None
    owner_sub: str
    created_at: datetime
    updated_at: datetime
    members: list[DomainMemberRead] = []
