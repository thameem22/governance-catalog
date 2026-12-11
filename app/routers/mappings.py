from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import CurrentUser, get_current_user
from app.core.exceptions import NotFoundError, ValidationError
from app.database import get_db
from app.persistence.asset_repo import AssetRepository
from app.persistence.mapping_repo import MappingRepository
from app.schemas.mapping import MappingCreate, MappingRead
from app.services.governance import require_domain_manager

router = APIRouter(prefix="/api/v1/domains/{domain_id}/mappings", tags=["mappings"])


@router.post("", response_model=MappingRead, status_code=201)
async def create_mapping(
    domain_id: str,
    body: MappingCreate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> MappingRead:
    """Create a logical → physical mapping for a domain asset."""
    await require_domain_manager(db, domain_id, user.sub)
    asset = await AssetRepository(db).get(body.data_asset_id)
    if asset is None or asset.domain_id != domain_id:
        raise ValidationError(
            "data_asset_id is not in this domain.", error_code="bad_asset"
        )
    row = await MappingRepository(db).create(
        domain_id=domain_id,
        logical_type=body.logical_type,
        logical_id=body.logical_id,
        logical_path=body.logical_path,
        data_asset_id=body.data_asset_id,
        physical_path=body.physical_path,
        mapping_notes=body.mapping_notes,
        created_by=user.sub,
    )
    await db.commit()
    return MappingRead.model_validate(row)


@router.get("", response_model=list[MappingRead])
async def list_mappings(
    domain_id: str,
    logical_type: str | None = Query(default=None),
    logical_id: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> list[MappingRead]:
    await require_domain_manager(db, domain_id, user.sub)
    if logical_type and logical_id:
        rows = await MappingRepository(db).list_for_logical(
            logical_type=logical_type, logical_id=logical_id
        )
        rows = [r for r in rows if r.domain_id == domain_id]
    else:
        rows = await MappingRepository(db).list_for_domain(domain_id)
    return [MappingRead.model_validate(r) for r in rows]


@router.get("/{mapping_id}", response_model=MappingRead)
async def get_mapping(
    domain_id: str,
    mapping_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> MappingRead:
    await require_domain_manager(db, domain_id, user.sub)
    row = await MappingRepository(db).get(mapping_id)
    if row is None or row.domain_id != domain_id:
        raise NotFoundError("Mapping not found.", error_code="mapping_not_found")
    return MappingRead.model_validate(row)
