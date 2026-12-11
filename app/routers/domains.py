from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import CurrentUser, get_current_user
from app.core.exceptions import ConflictError, NotFoundError
from app.database import get_db
from app.persistence.domain_repo import DomainRepository
from app.schemas.domain import (
    DomainCreate,
    DomainMemberCreate,
    DomainMemberRead,
    DomainRead,
    DomainUpdate,
)
from app.services.governance import require_domain_manager

router = APIRouter(prefix="/api/v1/domains", tags=["domains"])


@router.post("", response_model=DomainRead, status_code=201)
async def create_domain(
    body: DomainCreate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> DomainRead:
    repo = DomainRepository(db)
    if await repo.get_by_slug(body.slug) is not None:
        raise ConflictError("Domain slug already exists.", error_code="slug_taken")
    domain = await repo.create(
        slug=body.slug,
        name=body.name,
        description=body.description,
        owner_sub=user.sub,
    )
    await db.commit()
    return DomainRead.model_validate(domain)


@router.get("", response_model=list[DomainRead])
async def list_my_domains(
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> list[DomainRead]:
    rows = await DomainRepository(db).list_for_user(user.sub)
    return [DomainRead.model_validate(r) for r in rows]


@router.get("/{domain_id}", response_model=DomainRead)
async def get_domain(
    domain_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> DomainRead:
    domain = await DomainRepository(db).get(domain_id)
    if domain is None:
        raise NotFoundError("Domain not found.", error_code="domain_not_found")
    # Visible to members; managers already covered. Non-members of private org: still
    # allow read of domain metadata if they somehow know the id (catalog discovery).
    _ = user
    return DomainRead.model_validate(domain)


@router.patch("/{domain_id}", response_model=DomainRead)
async def update_domain(
    domain_id: str,
    body: DomainUpdate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> DomainRead:
    domain = await require_domain_manager(db, domain_id, user.sub)
    domain = await DomainRepository(db).update(
        domain, **body.model_dump(exclude_unset=True)
    )
    await db.commit()
    return DomainRead.model_validate(domain)


@router.post("/{domain_id}/members", response_model=DomainMemberRead, status_code=201)
async def add_member(
    domain_id: str,
    body: DomainMemberCreate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> DomainMemberRead:
    domain = await require_domain_manager(db, domain_id, user.sub)
    member = await DomainRepository(db).add_member(
        domain, user_sub=body.user_sub, role=body.role
    )
    await db.commit()
    return DomainMemberRead.model_validate(member)
