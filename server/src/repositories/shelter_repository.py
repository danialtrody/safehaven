import uuid
from functools import lru_cache
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from .base_repository import BaseRepository
from src.models.pledge_model import Pledge
from src.models.shelter_model import Shelter, ShelterStatus
from src.models.shelter_block_model import ShelterBlock


class ShelterRepository(BaseRepository[Shelter]):
    def __init__(self):
        super().__init__(Shelter)

    def _shelter_list_conditions(
        self,
        city: Optional[str] = None,
        status: Optional[ShelterStatus] = None,
        wheelchair: Optional[bool] = None,
    ) -> list:
        conds: list = []
        if city is not None:
            safe_city = city.replace("%", r"\%").replace("_", r"\_")
            conds.append(Shelter.city.ilike(f"%{safe_city}%", escape="\\"))
        if status is not None:
            conds.append(Shelter.status == status)
        if wheelchair is not None:
            conds.append(Shelter.is_wheelchair_accessible == wheelchair)
        return conds

    async def get_all_shelters(
        self,
        session: AsyncSession,
        city: Optional[str] = None,
        status: Optional[ShelterStatus] = None,
        wheelchair: Optional[bool] = None,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[list[Shelter], int]:
        conds = self._shelter_list_conditions(city, status, wheelchair)
        if conds:
            total = await self.count(session, *conds)
            query = select(Shelter).where(*conds)
        else:
            total = await self.count(session)
            query = select(Shelter)

        offset = (page - 1) * limit
        result = await session.execute(query.offset(offset).limit(limit))
        return list(result.scalars().all()), total

    async def get_shelters_where_citizen_has_pledges(
        self,
        session: AsyncSession,
        citizen_id: uuid.UUID,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[list[tuple[Shelter, bool]], int]:
        cid = str(citizen_id)
        pledged_shelter_ids = (
            select(Pledge.shelter_id)
            .where(Pledge.citizen_id == cid)
            .distinct()
            .subquery()
        )
        count_stmt = select(func.count()).select_from(pledged_shelter_ids)
        total = int((await session.execute(count_stmt)).scalar_one())

        offset = (page - 1) * limit
        query = (
            select(
                Shelter,
                func.coalesce(ShelterBlock.is_blocked, False).label("is_blocked"),
            )
            .join(pledged_shelter_ids, Shelter.id == pledged_shelter_ids.c.shelter_id)
            .outerjoin(
                ShelterBlock,
                (ShelterBlock.shelter_id == Shelter.id)
                & (ShelterBlock.citizen_id == cid),
            )
            .order_by(Shelter.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await session.execute(query)
        return [(shelter, bool(is_blocked)) for shelter, is_blocked in result.all()], total

    async def get_by_manager_id(self, session: AsyncSession, manager_id: str) -> Shelter | None:
        result = await session.execute(
            select(Shelter).where(Shelter.manager_id == manager_id).limit(1)
        )
        return result.scalar_one_or_none()


@lru_cache
def get_shelter_repository() -> ShelterRepository:
    return ShelterRepository()