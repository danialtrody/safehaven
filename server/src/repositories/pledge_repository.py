import uuid
from datetime import date
from functools import lru_cache
from typing import Optional
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from src.repositories.base_repository import BaseRepository
from src.models.need_model import Need
from src.models.pledge_model import Pledge, PledgeStatus
from src.models.shelter_block_model import ShelterBlock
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

    async def _paginated_pledges_for_shelter(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        *,
        citizen_id: Optional[uuid.UUID],
        status: Optional[PledgeStatus],
        category_id: Optional[uuid.UUID] = None,
        page: int,
        limit: int,
    ) -> tuple[list[Pledge], int]:
        conds = [Pledge.shelter_id == str(shelter_id)]
        if citizen_id is not None:
            conds.append(Pledge.citizen_id == str(citizen_id))
        if status is not None:
            conds.append(Pledge.status == status)

        base_select = select(Pledge)
        base_count = select(func.count()).select_from(Pledge)
        if category_id is not None:
            conds.append(Need.category_id == str(category_id))
            base_select = base_select.join(Need, Pledge.need_id == Need.id)
            base_count = base_count.join(Need, Pledge.need_id == Need.id)

        total = int((await session.execute(base_count.where(*conds))).scalar_one())

        offset = (page - 1) * limit
        query = (
            base_select
            .options(selectinload(Pledge.citizen), selectinload(Pledge.need))
            .where(*conds)
            .order_by(Pledge.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await session.execute(query)
        return list(result.scalars().all()), total

    async def get_citizen_pledges_for_shelter(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        citizen_id: uuid.UUID,
        status: Optional[PledgeStatus] = None,
        category_id: Optional[uuid.UUID] = None,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[list[Pledge], int]:
        return await self._paginated_pledges_for_shelter(
            session,
            shelter_id,
            citizen_id=citizen_id,
            status=status,
            category_id=category_id,
            page=page,
            limit=limit,
        )

    async def get_all_pledges_for_shelter(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        status: Optional[PledgeStatus] = None,
        category_id: Optional[uuid.UUID] = None,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[list[Pledge], int]:
        return await self._paginated_pledges_for_shelter(
            session,
            shelter_id,
            citizen_id=None,
            status=status,
            category_id=category_id,
            page=page,
            limit=limit,
        )


    async def get_status_counts_by_shelter_id(
        self,
        session: AsyncSession,
        shelter_id: str,
    ) -> list[tuple[str, str, str, bool, PledgeStatus, int]]:
        stmt = (
            select(
                User.id,
                User.full_name,
                User.phone_number,
                func.coalesce(ShelterBlock.is_blocked, False),
                Pledge.status,
                func.count(Pledge.id),
            )
            .select_from(Pledge)
            .join(User, User.id == Pledge.citizen_id)
            .outerjoin(
                ShelterBlock,
                (ShelterBlock.shelter_id == Pledge.shelter_id)
                & (ShelterBlock.citizen_id == Pledge.citizen_id),
            )
            .where(Pledge.shelter_id == shelter_id)
            .group_by(
                User.id,
                User.full_name,
                User.phone_number,
                ShelterBlock.is_blocked,
                Pledge.status,
            )
        )
        result = await session.execute(stmt)
        return [
            (citizen_id, full_name, phone_number, is_blocked, pledge_status, int(count))
            for citizen_id, full_name, phone_number, is_blocked, pledge_status, count in result.all()
        ]

    async def get_pledge_for_need(
        self, session: AsyncSession, pledge_id: uuid.UUID, need_id: uuid.UUID
    ) -> Pledge | None:
        result = await session.execute(
            select(Pledge)
            .where(
                Pledge.id == str(pledge_id),
                Pledge.need_id == str(need_id),
            )
            .with_for_update()
        )
        return result.scalar_one_or_none()

    async def get_pledges_for_citizen_at_shelter_by_status(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        citizen_id: uuid.UUID,
        status: Optional[PledgeStatus] = None,
    ) -> list[Pledge]:
        conds = [
            Need.shelter_id == str(shelter_id),
            Pledge.citizen_id == str(citizen_id),
        ]
        if status is not None:
            conds.append(Pledge.status == status)
        result = await session.execute(
            select(Pledge)
            .join(Need, Pledge.need_id == Need.id)
            .where(*conds)
            .with_for_update()
        )
        return list(result.scalars().all())

    async def get_active_expired_pledges(
        self, session: AsyncSession
    ) -> list[tuple[Pledge, str]]:
        """Returns (pledge, shelter_id) for all ACTIVE or PENDING pledges past their deadline."""
        today = date.today()
        result = await session.execute(
            select(Pledge, Need.shelter_id)
            .options(selectinload(Pledge.citizen), selectinload(Pledge.need))
            .join(Need, Pledge.need_id == Need.id)
            .where(
                Pledge.status.in_([PledgeStatus.ACTIVE, PledgeStatus.PENDING]),
                Pledge.deadline < today,
            )
            .with_for_update()
        )
        return [(row[0], row[1]) for row in result.all()]

    async def get_pledges_expiring_on(
        self, session: AsyncSession, target_date: date
    ) -> list[Pledge]:
        """Returns all ACTIVE or PENDING pledges whose deadline equals target_date."""
        result = await session.execute(
            select(Pledge)
            .options(
                selectinload(Pledge.citizen),
                selectinload(Pledge.need),
                selectinload(Pledge.shelter),
            )
            .where(
                Pledge.status.in_([PledgeStatus.ACTIVE, PledgeStatus.PENDING]),
                Pledge.deadline == target_date,
            )
        )
        return list(result.scalars().all())

    async def set_status(
        self, session: AsyncSession, pledge_id: uuid.UUID, new_status: PledgeStatus
    ) -> None:
        await session.execute(
            update(Pledge)
            .where(Pledge.id == str(pledge_id))
            .values(status=new_status)
        )
        await session.flush()


@lru_cache
def get_pledge_repository() -> PledgeRepository:
    return PledgeRepository()
