from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.asset import DataAsset
from app.persistence.ids import new_id


class AssetRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(
        self,
        *,
        domain_id: str,
        slug: str,
        name: str,
        description: str | None,
        asset_type: str,
        status: str,
        owner_sub: str,
        connection_meta: dict[str, Any] | None,
    ) -> DataAsset:
        row = DataAsset(
            id=new_id("asset"),
            domain_id=domain_id,
            slug=slug,
            name=name,
            description=description,
            asset_type=asset_type,
            status=status,
            owner_sub=owner_sub,
            connection_meta=connection_meta,
        )
        self.db.add(row)
        await self.db.flush()
        await self.db.refresh(row)
        return row

    async def get(self, asset_id: str) -> DataAsset | None:
        return await self.db.get(DataAsset, asset_id)

    async def list_for_domain(
        self, domain_id: str, *, asset_type: str | None = None
    ) -> list[DataAsset]:
        stmt = select(DataAsset).where(DataAsset.domain_id == domain_id)
        if asset_type:
            stmt = stmt.where(DataAsset.asset_type == asset_type)
        stmt = stmt.order_by(DataAsset.name)
        return list((await self.db.execute(stmt)).scalars().all())

    async def update(self, row: DataAsset, **fields) -> DataAsset:
        for key, value in fields.items():
            if value is not None or key in {"description", "connection_meta"}:
                setattr(row, key, value)
        await self.db.flush()
        await self.db.refresh(row)
        return row
