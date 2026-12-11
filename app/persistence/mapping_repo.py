from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.mapping import LogicalPhysicalMapping
from app.persistence.ids import new_id


class MappingRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(
        self,
        *,
        domain_id: str,
        logical_type: str,
        logical_id: str,
        logical_path: str | None,
        data_asset_id: str,
        physical_path: str,
        mapping_notes: str | None,
        created_by: str,
    ) -> LogicalPhysicalMapping:
        row = LogicalPhysicalMapping(
            id=new_id("map"),
            domain_id=domain_id,
            logical_type=logical_type,
            logical_id=logical_id,
            logical_path=logical_path,
            data_asset_id=data_asset_id,
            physical_path=physical_path,
            mapping_notes=mapping_notes,
            created_by=created_by,
        )
        self.db.add(row)
        await self.db.flush()
        await self.db.refresh(row)
        return row

    async def get(self, mapping_id: str) -> LogicalPhysicalMapping | None:
        return await self.db.get(LogicalPhysicalMapping, mapping_id)

    async def list_for_domain(self, domain_id: str) -> list[LogicalPhysicalMapping]:
        stmt = (
            select(LogicalPhysicalMapping)
            .where(LogicalPhysicalMapping.domain_id == domain_id)
            .order_by(LogicalPhysicalMapping.created_at.desc())
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def list_for_logical(
        self, *, logical_type: str, logical_id: str
    ) -> list[LogicalPhysicalMapping]:
        stmt = (
            select(LogicalPhysicalMapping)
            .where(
                LogicalPhysicalMapping.logical_type == logical_type,
                LogicalPhysicalMapping.logical_id == logical_id,
            )
            .order_by(LogicalPhysicalMapping.physical_path)
        )
        return list((await self.db.execute(stmt)).scalars().all())
