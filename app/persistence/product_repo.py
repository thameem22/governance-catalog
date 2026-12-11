from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import DataProduct, ReferenceProduct
from app.persistence.ids import new_id


class ProductRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_data_product(
        self,
        *,
        domain_id: str,
        slug: str,
        name: str,
        description: str | None,
        status: str,
        owner_sub: str,
    ) -> DataProduct:
        row = DataProduct(
            id=new_id("dp"),
            domain_id=domain_id,
            slug=slug,
            name=name,
            description=description,
            status=status,
            owner_sub=owner_sub,
        )
        self.db.add(row)
        await self.db.flush()
        await self.db.refresh(row)
        return row

    async def get_data_product(self, product_id: str) -> DataProduct | None:
        return await self.db.get(DataProduct, product_id)

    async def list_data_products(self, domain_id: str) -> list[DataProduct]:
        stmt = (
            select(DataProduct)
            .where(DataProduct.domain_id == domain_id)
            .order_by(DataProduct.name)
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def update_data_product(self, row: DataProduct, **fields) -> DataProduct:
        for key, value in fields.items():
            if value is not None or key in {"description"}:
                setattr(row, key, value)
        await self.db.flush()
        await self.db.refresh(row)
        return row

    async def create_reference_product(
        self,
        *,
        domain_id: str,
        slug: str,
        name: str,
        description: str | None,
        status: str,
        owner_sub: str,
    ) -> ReferenceProduct:
        row = ReferenceProduct(
            id=new_id("rp"),
            domain_id=domain_id,
            slug=slug,
            name=name,
            description=description,
            status=status,
            owner_sub=owner_sub,
        )
        self.db.add(row)
        await self.db.flush()
        await self.db.refresh(row)
        return row

    async def get_reference_product(self, product_id: str) -> ReferenceProduct | None:
        return await self.db.get(ReferenceProduct, product_id)

    async def list_reference_products(self, domain_id: str) -> list[ReferenceProduct]:
        stmt = (
            select(ReferenceProduct)
            .where(ReferenceProduct.domain_id == domain_id)
            .order_by(ReferenceProduct.name)
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def update_reference_product(
        self, row: ReferenceProduct, **fields
    ) -> ReferenceProduct:
        for key, value in fields.items():
            if value is not None or key in {"description"}:
                setattr(row, key, value)
        await self.db.flush()
        await self.db.refresh(row)
        return row
