from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import CurrentUser, get_current_user
from app.core.exceptions import NotFoundError
from app.database import get_db
from app.persistence.asset_repo import AssetRepository
from app.schemas.asset import DataAssetCreate, DataAssetRead, DataAssetUpdate
from app.services.governance import require_domain_manager

router = APIRouter(prefix="/api/v1/domains/{domain_id}/assets", tags=["assets"])


@router.post("", response_model=DataAssetRead, status_code=201)
async def register_asset(
    domain_id: str,
    body: DataAssetCreate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> DataAssetRead:
    """Register a physical asset (Postgres DB, API, file store, …)."""
    await require_domain_manager(db, domain_id, user.sub)
    row = await AssetRepository(db).create(
        domain_id=domain_id,
        slug=body.slug,
        name=body.name,
        description=body.description,
        asset_type=body.asset_type,
        status=body.status,
        owner_sub=user.sub,
        connection_meta=body.connection_meta,
    )
    await db.commit()
    return DataAssetRead.model_validate(row)


@router.get("", response_model=list[DataAssetRead])
async def list_assets(
    domain_id: str,
    asset_type: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> list[DataAssetRead]:
    await require_domain_manager(db, domain_id, user.sub)
    rows = await AssetRepository(db).list_for_domain(domain_id, asset_type=asset_type)
    return [DataAssetRead.model_validate(r) for r in rows]


@router.get("/{asset_id}", response_model=DataAssetRead)
async def get_asset(
    domain_id: str,
    asset_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> DataAssetRead:
    await require_domain_manager(db, domain_id, user.sub)
    row = await AssetRepository(db).get(asset_id)
    if row is None or row.domain_id != domain_id:
        raise NotFoundError("Data asset not found.", error_code="asset_not_found")
    return DataAssetRead.model_validate(row)


@router.patch("/{asset_id}", response_model=DataAssetRead)
async def update_asset(
    domain_id: str,
    asset_id: str,
    body: DataAssetUpdate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> DataAssetRead:
    await require_domain_manager(db, domain_id, user.sub)
    row = await AssetRepository(db).get(asset_id)
    if row is None or row.domain_id != domain_id:
        raise NotFoundError("Data asset not found.", error_code="asset_not_found")
    row = await AssetRepository(db).update(row, **body.model_dump(exclude_unset=True))
    await db.commit()
    return DataAssetRead.model_validate(row)
