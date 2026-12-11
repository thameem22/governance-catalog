from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.access import AccessRequest, DatasetGrant


class AccessRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def has_grant(self, dataset_id: str, user_sub: str) -> bool:
        stmt = select(DatasetGrant.id).where(
            DatasetGrant.dataset_id == dataset_id,
            DatasetGrant.grantee_sub == user_sub,
        )
        return (await self.db.execute(stmt)).scalar_one_or_none() is not None

    async def create_grant(
        self,
        *,
        dataset_id: str,
        grantee_sub: str,
        granted_by: str,
        source: str = "manual",
    ) -> DatasetGrant:
        grant = DatasetGrant(
            dataset_id=dataset_id,
            grantee_sub=grantee_sub,
            granted_by=granted_by,
            source=source,
        )
        self.db.add(grant)
        await self.db.flush()
        await self.db.refresh(grant)
        return grant

    async def list_grants(self, dataset_id: str) -> list[DatasetGrant]:
        stmt = (
            select(DatasetGrant)
            .where(DatasetGrant.dataset_id == dataset_id)
            .order_by(DatasetGrant.created_at)
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def get_pending(
        self, dataset_id: str, requester_sub: str
    ) -> AccessRequest | None:
        stmt = select(AccessRequest).where(
            AccessRequest.dataset_id == dataset_id,
            AccessRequest.requester_sub == requester_sub,
            AccessRequest.status == "pending",
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def create_request(
        self,
        *,
        dataset_id: str,
        requester_sub: str,
        owner_sub: str,
        message: str | None,
        expires_at: datetime,
    ) -> AccessRequest:
        req = AccessRequest(
            dataset_id=dataset_id,
            requester_sub=requester_sub,
            owner_sub=owner_sub,
            status="pending",
            message=message,
            expires_at=expires_at,
        )
        self.db.add(req)
        await self.db.flush()
        await self.db.refresh(req)
        return req

    async def get_request(self, request_id: int) -> AccessRequest | None:
        return await self.db.get(AccessRequest, request_id)

    async def list_for_owner(self, owner_sub: str) -> list[AccessRequest]:
        stmt = (
            select(AccessRequest)
            .where(AccessRequest.owner_sub == owner_sub)
            .order_by(AccessRequest.created_at.desc())
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def resolve(
        self, req: AccessRequest, *, status: str, resolved_at: datetime
    ) -> AccessRequest:
        req.status = status
        req.resolved_at = resolved_at
        await self.db.flush()
        await self.db.refresh(req)
        return req
