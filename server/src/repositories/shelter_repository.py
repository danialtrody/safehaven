import uuid
from functools import lru_cache
from typing import Optional

from sqlalchemy import distinct, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from .base_repository import BaseRepository
from src.models.pledge_model import Pledge
from src.models.shelter_model import Shelter, ShelterStatus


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
    ) -> tuple[list[Shelter], int]:
        cid = str(citizen_id)
        count_stmt = select(func.count(distinct(Pledge.shelter_id))).where(Pledge.citizen_id == cid)
        total = int((await session.execute(count_stmt)).scalar_one())

        offset = (page - 1) * limit
        query = (
            select(Shelter)
            .join(Pledge, Shelter.id == Pledge.shelter_id)
            .where(Pledge.citizen_id == cid)
            .group_by(Shelter.id)
            .order_by(Shelter.created_at.desc())
            .offset(offset)
            .limit(limit)
        )
        result = await session.execute(query)
        return list(result.scalars().all()), total

    async def get_by_manager_id(self, session: AsyncSession, manager_id: str) -> Shelter | None:
        result = await session.execute(
            select(Shelter).where(Shelter.manager_id == manager_id).limit(1)
        )
        return result.scalar_one_or_none()


@lru_cache
def get_shelter_repository() -> ShelterRepository:
    return ShelterRepository()