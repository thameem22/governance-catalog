from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.dataset import Dataset
from app.persistence.ids import new_id


def tags_to_str(tags: list[str] | None) -> str | None:
    if not tags:
        return None
    return ",".join(t.strip() for t in tags if t.strip())


def tags_from_str(raw: str | None) -> list[str] | None:
    if not raw:
        return None
    return [t for t in raw.split(",") if t]


class DatasetRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(
        self,
        *,
        domain_id: str,
        slug: str,
        title: str,
        description: str | None,
        status: str,
        is_private: bool,
        owner_sub: str,
        license_id: str | None,
        theme: str | None,
        tags: list[str] | None,
        data_product_id: str | None,
        reference_product_id: str | None,
    ) -> Dataset:
        row = Dataset(
            id=new_id("ds"),
            domain_id=domain_id,
            slug=slug,
            title=title,
            description=description,
            status=status,
            is_private=is_private,
            owner_sub=owner_sub,
            license_id=license_id,
            theme=theme,
            tags=tags_to_str(tags),
            data_product_id=data_product_id,
            reference_product_id=reference_product_id,
        )
        self.db.add(row)
        await self.db.flush()
        await self.db.refresh(row)
        return row

    async def get(self, dataset_id: str) -> Dataset | None:
        return await self.db.get(Dataset, dataset_id)

    async def list_for_domain(self, domain_id: str) -> list[Dataset]:
        stmt = (
            select(Dataset)
            .where(Dataset.domain_id == domain_id)
            .order_by(Dataset.title)
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def list_public_catalog(self) -> list[Dataset]:
        stmt = (
            select(Dataset)
            .where(Dataset.is_private.is_(False), Dataset.status == "published")
            .order_by(Dataset.title)
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def update(self, row: Dataset, **fields) -> Dataset:
        if "tags" in fields:
            fields["tags"] = tags_to_str(fields["tags"])
        for key, value in fields.items():
            if value is not None or key in {"description", "license_id", "theme", "tags"}:
                setattr(row, key, value)
        await self.db.flush()
        await self.db.refresh(row)
        return row
