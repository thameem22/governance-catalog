from __future__ import annotations

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.domain import Domain, DomainMember
from app.persistence.ids import new_id


class DomainRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(
        self,
        *,
        slug: str,
        name: str,
        description: str | None,
        owner_sub: str,
    ) -> Domain:
        domain = Domain(
            id=new_id("dom"),
            slug=slug,
            name=name,
            description=description,
            owner_sub=owner_sub,
        )
        domain.members.append(
            DomainMember(user_sub=owner_sub, role="owner")
        )
        self.db.add(domain)
        await self.db.flush()
        await self.db.refresh(domain)
        return domain

    async def get(self, domain_id: str) -> Domain | None:
        stmt = (
            select(Domain)
            .where(Domain.id == domain_id)
            .options(selectinload(Domain.members))
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Domain | None:
        stmt = (
            select(Domain)
            .where(Domain.slug == slug)
            .options(selectinload(Domain.members))
        )
        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def list_for_user(self, user_sub: str) -> list[Domain]:
        stmt = (
            select(Domain)
            .outerjoin(DomainMember, DomainMember.domain_id == Domain.id)
            .where(
                or_(
                    Domain.owner_sub == user_sub,
                    DomainMember.user_sub == user_sub,
                )
            )
            .options(selectinload(Domain.members))
            .distinct()
            .order_by(Domain.name)
        )
        return list((await self.db.execute(stmt)).scalars().all())

    async def update(self, domain: Domain, **fields) -> Domain:
        for key, value in fields.items():
            if value is not None or key == "description":
                setattr(domain, key, value)
        await self.db.flush()
        await self.db.refresh(domain)
        return domain

    async def add_member(
        self, domain: Domain, *, user_sub: str, role: str
    ) -> DomainMember:
        member = DomainMember(domain_id=domain.id, user_sub=user_sub, role=role)
        self.db.add(member)
        await self.db.flush()
        await self.db.refresh(member)
        return member

    async def user_can_manage(self, domain: Domain, user_sub: str) -> bool:
        if domain.owner_sub == user_sub:
            return True
        for m in domain.members or []:
            if m.user_sub == user_sub and m.role in {"owner", "steward"}:
                return True
        return False
