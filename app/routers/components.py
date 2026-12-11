from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import CurrentUser, get_current_user
from app.core.exceptions import NotFoundError, ValidationError
from app.database import get_db
from app.persistence.asset_repo import AssetRepository
from app.persistence.component_repo import ComponentRepository
from app.persistence.dataset_repo import DatasetRepository
from app.persistence.product_repo import ProductRepository
from app.schemas.component import ComponentCreate, ComponentRead, ComponentUpdate
from app.services.governance import require_domain_manager

router = APIRouter(
    prefix="/api/v1/domains/{domain_id}/data-products/{product_id}/components",
    tags=["components"],
)


@router.post("", response_model=ComponentRead, status_code=201)
async def add_component(
    domain_id: str,
    product_id: str,
    body: ComponentCreate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> ComponentRead:
    await require_domain_manager(db, domain_id, user.sub)
    product = await ProductRepository(db).get_data_product(product_id)
    if product is None or product.domain_id != domain_id:
        raise NotFoundError("Data product not found.", error_code="product_not_found")

    if body.dataset_id:
        ds = await DatasetRepository(db).get(body.dataset_id)
        if ds is None or ds.domain_id != domain_id:
            raise ValidationError("dataset_id not in domain.", error_code="bad_dataset")
    if body.data_asset_id:
        asset = await AssetRepository(db).get(body.data_asset_id)
        if asset is None or asset.domain_id != domain_id:
            raise ValidationError("data_asset_id not in domain.", error_code="bad_asset")

    row = await ComponentRepository(db).create(
        data_product_id=product_id,
        name=body.name,
        description=body.description,
        component_role=body.component_role,
        dataset_id=body.dataset_id,
        data_asset_id=body.data_asset_id,
        sort_order=body.sort_order,
    )
    await db.commit()
    return ComponentRead.model_validate(row)


@router.get("", response_model=list[ComponentRead])
async def list_components(
    domain_id: str,
    product_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> list[ComponentRead]:
    _ = user
    product = await ProductRepository(db).get_data_product(product_id)
    if product is None or product.domain_id != domain_id:
        raise NotFoundError("Data product not found.", error_code="product_not_found")
    rows = await ComponentRepository(db).list_for_product(product_id)
    return [ComponentRead.model_validate(r) for r in rows]


@router.patch("/{component_id}", response_model=ComponentRead)
async def update_component(
    domain_id: str,
    product_id: str,
    component_id: str,
    body: ComponentUpdate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> ComponentRead:
    await require_domain_manager(db, domain_id, user.sub)
    row = await ComponentRepository(db).get(component_id)
    if row is None or row.data_product_id != product_id:
        raise NotFoundError("Component not found.", error_code="component_not_found")
    row = await ComponentRepository(db).update(row, **body.model_dump(exclude_unset=True))
    await db.commit()
    return ComponentRead.model_validate(row)
