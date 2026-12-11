from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.persistence.dataset_repo import DatasetRepository
from app.schemas.dataset import DatasetRead
from app.services.governance import dataset_to_read

router = APIRouter(prefix="/api/v1/catalog", tags=["catalog"])


@router.get("/datasets", response_model=list[DatasetRead])
async def public_catalog(db: AsyncSession = Depends(get_db)) -> list[DatasetRead]:
    """Public published datasets only (private rows never appear here)."""
    rows = await DatasetRepository(db).list_public_catalog()
    return [dataset_to_read(r) for r in rows]
