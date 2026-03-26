import uuid
from functools import lru_cache
from typing import Optional
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from src.repositories.base_repository import BaseRepository
from src.models.pledge_model import Pledge, PledgeStatus
from src.models.user_model import User


class PledgeRepository(BaseRepository[Pledge]):
    def __init__(self):
        super().__init__(Pledge)

    async def get_pending_pledge_for_need(self, session: AsyncSession, need_id: uuid.UUID) -> Pledge | None:
        result = await session.execute(
            select(Pledge)
            .where(Pledge.need_id == str(need_id), Pledge.status == PledgeStatus.PENDING)
            .with_for_update()
        )
        return result.scalar_one_or_none()

    async def get_citizen_pledges_for_shelter(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        citizen_id: uuid.UUID,
        status: Optional[PledgeStatus] = None,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[list[Pledge], int]:
        conds = [
            Pledge.shelter_id == str(shelter_id),
            Pledge.citizen_id == str(citizen_id),
        ]
        if status is not None:
            conds.append(Pledge.status == status)

        count_stmt = (
            select(func.count())
            .select_from(Pledge)
            .where(*conds)
        )
        total_result = await session.execute(count_stmt)
        total = int(total_result.scalar_one())

        offset = (page - 1) * limit
        query = (
            select(Pledge)
            .options(selectinload(Pledge.citizen))
            .where(*conds)
            .order_by(Pledge.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await session.execute(query)
        return list(result.scalars().all()), total

    async def get_all_pledges_for_shelter(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        status: Optional[PledgeStatus] = None,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[list[Pledge], int]:
        conds = [Pledge.shelter_id == str(shelter_id)]
        if status is not None:
            conds.append(Pledge.status == status)

        count_stmt = (
            select(func.count())
            .select_from(Pledge)
            .where(*conds)
        )
        total_result = await session.execute(count_stmt)
        total = int(total_result.scalar_one())

        offset = (page - 1) * limit
        query = (
            select(Pledge)
            .options(selectinload(Pledge.citizen))
            .where(*conds)
            .order_by(Pledge.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await session.execute(query)
        return list(result.scalars().all()), total


    async def get_status_counts_by_shelter_id(
        self,
        session: AsyncSession,
        shelter_id: str,
    ) -> list[tuple[str, str, str, PledgeStatus, int]]:
        stmt = (
            select(
                User.id,
                User.full_name,
                User.phone_number,
                Pledge.status,
                func.count(Pledge.id),
            )
            .select_from(Pledge)
            .join(User, User.id == Pledge.citizen_id)
            .where(Pledge.shelter_id == shelter_id)
            .group_by(User.id, User.full_name, User.phone_number, Pledge.status)
        )
        result = await session.execute(stmt)
        return [
            (citizen_id, full_name, phone_number, pledge_status, int(count))
            for citizen_id, full_name, phone_number, pledge_status, count in result.all()
        ]

@lru_cache
def get_pledge_repository() -> PledgeRepository:
    return PledgeRepository()
