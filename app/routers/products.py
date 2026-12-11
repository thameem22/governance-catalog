from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import CurrentUser, get_current_user
from app.core.exceptions import NotFoundError
from app.database import get_db
from app.persistence.product_repo import ProductRepository
from app.schemas.product import (
    DataProductCreate,
    DataProductRead,
    DataProductUpdate,
    ReferenceProductCreate,
    ReferenceProductRead,
    ReferenceProductUpdate,
)
from app.services.governance import require_domain_manager

router = APIRouter(prefix="/api/v1/domains/{domain_id}", tags=["products"])


@router.post("/data-products", response_model=DataProductRead, status_code=201)
async def create_data_product(
    domain_id: str,
    body: DataProductCreate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> DataProductRead:
    await require_domain_manager(db, domain_id, user.sub)
    row = await ProductRepository(db).create_data_product(
        domain_id=domain_id,
        slug=body.slug,
        name=body.name,
        description=body.description,
        status=body.status,
        owner_sub=user.sub,
    )
    await db.commit()
    return DataProductRead.model_validate(row)


@router.get("/data-products", response_model=list[DataProductRead])
async def list_data_products(
    domain_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> list[DataProductRead]:
    _ = user
    rows = await ProductRepository(db).list_data_products(domain_id)
    return [DataProductRead.model_validate(r) for r in rows]


@router.get("/data-products/{product_id}", response_model=DataProductRead)
async def get_data_product(
    domain_id: str,
    product_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> DataProductRead:
    _ = user
    row = await ProductRepository(db).get_data_product(product_id)
    if row is None or row.domain_id != domain_id:
        raise NotFoundError("Data product not found.", error_code="product_not_found")
    return DataProductRead.model_validate(row)


@router.patch("/data-products/{product_id}", response_model=DataProductRead)
async def update_data_product(
    domain_id: str,
    product_id: str,
    body: DataProductUpdate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> DataProductRead:
    await require_domain_manager(db, domain_id, user.sub)
    row = await ProductRepository(db).get_data_product(product_id)
    if row is None or row.domain_id != domain_id:
        raise NotFoundError("Data product not found.", error_code="product_not_found")
    row = await ProductRepository(db).update_data_product(
        row, **body.model_dump(exclude_unset=True)
    )
    await db.commit()
    return DataProductRead.model_validate(row)


@router.post("/reference-products", response_model=ReferenceProductRead, status_code=201)
async def create_reference_product(
    domain_id: str,
    body: ReferenceProductCreate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> ReferenceProductRead:
    await require_domain_manager(db, domain_id, user.sub)
    row = await ProductRepository(db).create_reference_product(
        domain_id=domain_id,
        slug=body.slug,
        name=body.name,
        description=body.description,
        status=body.status,
        owner_sub=user.sub,
    )
    await db.commit()
    return ReferenceProductRead.model_validate(row)


@router.get("/reference-products", response_model=list[ReferenceProductRead])
async def list_reference_products(
    domain_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> list[ReferenceProductRead]:
    _ = user
    rows = await ProductRepository(db).list_reference_products(domain_id)
    return [ReferenceProductRead.model_validate(r) for r in rows]


@router.patch("/reference-products/{product_id}", response_model=ReferenceProductRead)
async def update_reference_product(
    domain_id: str,
    product_id: str,
    body: ReferenceProductUpdate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> ReferenceProductRead:
    await require_domain_manager(db, domain_id, user.sub)
    row = await ProductRepository(db).get_reference_product(product_id)
    if row is None or row.domain_id != domain_id:
        raise NotFoundError(
            "Reference product not found.", error_code="reference_not_found"
        )
    row = await ProductRepository(db).update_reference_product(
        row, **body.model_dump(exclude_unset=True)
    )
    await db.commit()
    return ReferenceProductRead.model_validate(row)
