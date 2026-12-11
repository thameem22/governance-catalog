from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import CurrentUser, get_current_user, get_optional_user
from app.core.exceptions import NotFoundError, ValidationError
from app.database import get_db
from app.persistence.dataset_repo import DatasetRepository
from app.persistence.product_repo import ProductRepository
from app.schemas.dataset import DatasetCreate, DatasetRead, DatasetUpdate
from app.services.governance import (
    dataset_to_read,
    get_accessible_dataset,
    require_domain_manager,
    user_has_dataset_access,
)

router = APIRouter(tags=["datasets"])


@router.post(
    "/api/v1/domains/{domain_id}/datasets",
    response_model=DatasetRead,
    status_code=201,
)
async def register_dataset(
    domain_id: str,
    body: DatasetCreate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> DatasetRead:
    """Domain owners register a dataset under a data or reference product."""
    await require_domain_manager(db, domain_id, user.sub)
    products = ProductRepository(db)
    if body.data_product_id:
        dp = await products.get_data_product(body.data_product_id)
        if dp is None or dp.domain_id != domain_id:
            raise ValidationError(
                "data_product_id is not in this domain.",
                error_code="bad_data_product",
            )
    if body.reference_product_id:
        rp = await products.get_reference_product(body.reference_product_id)
        if rp is None or rp.domain_id != domain_id:
            raise ValidationError(
                "reference_product_id is not in this domain.",
                error_code="bad_reference_product",
            )

    row = await DatasetRepository(db).create(
        domain_id=domain_id,
        slug=body.slug,
        title=body.title,
        description=body.description,
        status=body.status,
        is_private=body.is_private,
        owner_sub=user.sub,
        license_id=body.license_id,
        theme=body.theme,
        tags=body.tags,
        data_product_id=body.data_product_id,
        reference_product_id=body.reference_product_id,
    )
    await db.commit()
    return dataset_to_read(row)


@router.get("/api/v1/domains/{domain_id}/datasets", response_model=list[DatasetRead])
async def list_domain_datasets(
    domain_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser | None = Depends(get_optional_user),
) -> list[DatasetRead]:
    rows = await DatasetRepository(db).list_for_domain(domain_id)
    out: list[DatasetRead] = []
    for row in rows:
        if await user_has_dataset_access(db, row, user.sub if user else None):
            out.append(dataset_to_read(row))
    return out


@router.get("/api/v1/datasets/{dataset_id}", response_model=DatasetRead)
async def get_dataset(
    dataset_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser | None = Depends(get_optional_user),
) -> DatasetRead:
    ds = await get_accessible_dataset(db, dataset_id, user.sub if user else None)
    return dataset_to_read(ds)


@router.patch("/api/v1/datasets/{dataset_id}", response_model=DatasetRead)
async def update_dataset(
    dataset_id: str,
    body: DatasetUpdate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> DatasetRead:
    ds = await DatasetRepository(db).get(dataset_id)
    if ds is None:
        raise NotFoundError("Dataset not found.", error_code="dataset_not_found")
    await require_domain_manager(db, ds.domain_id, user.sub)
    ds = await DatasetRepository(db).update(ds, **body.model_dump(exclude_unset=True))
    await db.commit()
    return dataset_to_read(ds)
