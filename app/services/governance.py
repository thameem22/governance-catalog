from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError, ValidationError
from app.models.dataset import Dataset
from app.models.domain import Domain
from app.persistence.access_repo import AccessRepository
from app.persistence.dataset_repo import DatasetRepository, tags_from_str
from app.persistence.domain_repo import DomainRepository
from app.schemas.access import AccessStatus
from app.schemas.dataset import DatasetRead


def _now() -> datetime:
    return datetime.now(timezone.utc)


def dataset_to_read(ds: Dataset) -> DatasetRead:
    return DatasetRead(
        id=ds.id,
        domain_id=ds.domain_id,
        data_product_id=ds.data_product_id,
        reference_product_id=ds.reference_product_id,
        slug=ds.slug,
        title=ds.title,
        description=ds.description,
        status=ds.status,
        is_private=ds.is_private,
        owner_sub=ds.owner_sub,
        license_id=ds.license_id,
        theme=ds.theme,
        tags=tags_from_str(ds.tags),
        created_at=ds.created_at,
        updated_at=ds.updated_at,
    )


async def require_domain_manager(
    db: AsyncSession, domain_id: str, user_sub: str
) -> Domain:
    repo = DomainRepository(db)
    domain = await repo.get(domain_id)
    if domain is None:
        raise NotFoundError("Domain not found.", error_code="domain_not_found")
    if not await repo.user_can_manage(domain, user_sub):
        raise ForbiddenError(
            "Only domain owners/stewards can manage this domain.",
            error_code="domain_forbidden",
        )
    return domain


async def user_has_dataset_access(
    db: AsyncSession, dataset: Dataset, user_sub: str | None
) -> bool:
    if not dataset.is_private:
        return True
    if user_sub is None:
        return False
    if dataset.owner_sub == user_sub:
        return True
    domain_repo = DomainRepository(db)
    domain = await domain_repo.get(dataset.domain_id)
    if domain is not None and await domain_repo.user_can_manage(domain, user_sub):
        return True
    return await AccessRepository(db).has_grant(dataset.id, user_sub)


async def get_accessible_dataset(
    db: AsyncSession, dataset_id: str, user_sub: str | None
) -> Dataset:
    ds = await DatasetRepository(db).get(dataset_id)
    if ds is None:
        raise NotFoundError("Dataset not found.", error_code="dataset_not_found")
    if not await user_has_dataset_access(db, ds, user_sub):
        raise ForbiddenError(
            "You do not have access to this dataset.",
            error_code="dataset_forbidden",
        )
    return ds


async def access_status(
    db: AsyncSession, dataset_id: str, user_sub: str | None
) -> AccessStatus:
    ds = await DatasetRepository(db).get(dataset_id)
    if ds is None:
        raise NotFoundError("Dataset not found.", error_code="dataset_not_found")
    is_owner = user_sub is not None and ds.owner_sub == user_sub
    has_access = await user_has_dataset_access(db, ds, user_sub)
    pending_id = None
    if user_sub and ds.is_private and not has_access:
        pending = await AccessRepository(db).get_pending(dataset_id, user_sub)
        pending_id = pending.id if pending else None
    return AccessStatus(
        dataset_id=ds.id,
        is_private=ds.is_private,
        has_access=has_access,
        is_owner=is_owner,
        pending_request_id=pending_id,
    )


async def create_access_request(
    db: AsyncSession, *, dataset_id: str, requester_sub: str, message: str | None
):
    ds = await DatasetRepository(db).get(dataset_id)
    if ds is None:
        raise NotFoundError("Dataset not found.", error_code="dataset_not_found")
    if not ds.is_private:
        raise ValidationError(
            "Dataset is public; no access request is required.",
            error_code="dataset_public",
        )
    if ds.owner_sub == requester_sub:
        raise ConflictError("You already own this dataset.", error_code="self_request")

    access = AccessRepository(db)
    if await access.has_grant(dataset_id, requester_sub):
        raise ConflictError(
            "You already have access to this dataset.",
            error_code="already_granted",
        )
    existing = await access.get_pending(dataset_id, requester_sub)
    if existing is not None:
        raise ConflictError(
            "You already have a pending request for this dataset.",
            error_code="duplicate_request",
            details={"id": existing.id},
        )

    expires = _now() + timedelta(days=settings.access_request_expiry_days)
    return await access.create_request(
        dataset_id=dataset_id,
        requester_sub=requester_sub,
        owner_sub=ds.owner_sub,
        message=message,
        expires_at=expires,
    )


async def decide_access_request(
    db: AsyncSession,
    *,
    request_id: int,
    actor_sub: str,
    accept: bool,
):
    access = AccessRepository(db)
    req = await access.get_request(request_id)
    if req is None:
        raise NotFoundError("Access request not found.", error_code="request_not_found")
    if req.owner_sub != actor_sub:
        # also allow domain managers
        ds = await DatasetRepository(db).get(req.dataset_id)
        if ds is None:
            raise NotFoundError("Dataset not found.", error_code="dataset_not_found")
        await require_domain_manager(db, ds.domain_id, actor_sub)

    if req.status != "pending":
        raise ConflictError(
            f"Request is already {req.status}.",
            error_code="request_not_pending",
        )

    status = "accepted" if accept else "rejected"
    req = await access.resolve(req, status=status, resolved_at=_now())
    if accept:
        if not await access.has_grant(req.dataset_id, req.requester_sub):
            await access.create_grant(
                dataset_id=req.dataset_id,
                grantee_sub=req.requester_sub,
                granted_by=actor_sub,
                source="access_request",
            )
    return req
