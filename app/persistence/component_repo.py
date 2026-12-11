from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.component import DataProductComponent
from app.persistence.ids import new_id


class ComponentRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(
        self,
        *,
        data_product_id: str,
        name: str,
        description: str | None,
        component_role: str,
        dataset_id: str | None,
        data_asset_id: str | None,
        sort_order: int,
    ) -> DataProductComponent:
        row = DataProductComponent(
            id=new_id("comp"),
            data_product_id=data_product_id,
            name=name,
            description=description,
            component_role=component_role,
            dataset_id=dataset_id,
            data_asset_id=data_asset_id,
            sort_order=sort_order,
        )
        self.db.add(row)
        await self.db.flush()
        await self.db.refresh(row)
        return row

    async def get(self, component_id: str) -> DataProductComponent | None:
        return await self.db.get(DataProductComponent, component_id)

    async def list_for_product(self, data_product_id: str) -> list[DataProductComponent]:
        stmt = (
            select(DataProductComponent)
            .where(DataProductComponent.data_product_id == data_product_id)
            .order_by(DataProductComponent.sort_order, DataProductComponent.name)
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def update(self, row: DataProductComponent, **fields) -> DataProductComponent:
        for key, value in fields.items():
            if value is not None or key in {
                "description",
                "dataset_id",
                "data_asset_id",
            }:
                setattr(row, key, value)
        await self.db.flush()
        await self.db.refresh(row)
        return row
