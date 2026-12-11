from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.auth import CurrentUser, get_current_user, get_optional_user
from app.core.exceptions import NotFoundError
from app.database import get_db
from app.persistence.access_repo import AccessRepository
from app.persistence.dataset_repo import DatasetRepository
from app.schemas.access import (
    AccessRequestCreate,
    AccessRequestRead,
    AccessStatus,
    GrantCreate,
    GrantRead,
)
from app.services.governance import (
    access_status,
    create_access_request,
    decide_access_request,
    require_domain_manager,
)

router = APIRouter(prefix="/api/v1/access", tags=["access"])


@router.get("/datasets/{dataset_id}/status", response_model=AccessStatus)
async def dataset_access_status(
    dataset_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser | None = Depends(get_optional_user),
) -> AccessStatus:
    return await access_status(db, dataset_id, user.sub if user else None)


@router.post("/requests", response_model=AccessRequestRead, status_code=201)
async def request_access(
    body: AccessRequestCreate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> AccessRequestRead:
    req = await create_access_request(
        db,
        dataset_id=body.dataset_id,
        requester_sub=user.sub,
        message=body.message,
    )
    await db.commit()
    return AccessRequestRead.model_validate(req)


@router.post("/requests/{request_id}/accept", response_model=AccessRequestRead)
async def accept_request(
    request_id: int,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> AccessRequestRead:
    req = await decide_access_request(
        db, request_id=request_id, actor_sub=user.sub, accept=True
    )
    await db.commit()
    return AccessRequestRead.model_validate(req)


@router.post("/requests/{request_id}/reject", response_model=AccessRequestRead)
async def reject_request(
    request_id: int,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> AccessRequestRead:
    req = await decide_access_request(
        db, request_id=request_id, actor_sub=user.sub, accept=False
    )
    await db.commit()
    return AccessRequestRead.model_validate(req)


@router.get("/requests/inbox", response_model=list[AccessRequestRead])
async def inbox(
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> list[AccessRequestRead]:
    rows = await AccessRepository(db).list_for_owner(user.sub)
    return [AccessRequestRead.model_validate(r) for r in rows]


@router.post(
    "/datasets/{dataset_id}/grants",
    response_model=GrantRead,
    status_code=201,
)
async def grant_access(
    dataset_id: str,
    body: GrantCreate,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> GrantRead:
    ds = await DatasetRepository(db).get(dataset_id)
    if ds is None:
        raise NotFoundError("Dataset not found.", error_code="dataset_not_found")
    await require_domain_manager(db, ds.domain_id, user.sub)
    access = AccessRepository(db)
    if await access.has_grant(dataset_id, body.grantee_sub):
        grants = await access.list_grants(dataset_id)
        existing = next(g for g in grants if g.grantee_sub == body.grantee_sub)
        return GrantRead.model_validate(existing)
    grant = await access.create_grant(
        dataset_id=dataset_id,
        grantee_sub=body.grantee_sub,
        granted_by=user.sub,
        source="manual",
    )
    await db.commit()
    return GrantRead.model_validate(grant)


@router.get("/datasets/{dataset_id}/grants", response_model=list[GrantRead])
async def list_grants(
    dataset_id: str,
    db: AsyncSession = Depends(get_db),
    user: CurrentUser = Depends(get_current_user),
) -> list[GrantRead]:
    ds = await DatasetRepository(db).get(dataset_id)
    if ds is None:
        raise NotFoundError("Dataset not found.", error_code="dataset_not_found")
    await require_domain_manager(db, ds.domain_id, user.sub)
    rows = await AccessRepository(db).list_grants(dataset_id)
    return [GrantRead.model_validate(r) for r in rows]
