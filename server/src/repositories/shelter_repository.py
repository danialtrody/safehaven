from functools import lru_cache
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .base_repository import BaseRepository
from src.models.shelter_model import Shelter, ShelterStatus
from typing import Optional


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

    async def get_by_manager_id(self, session: AsyncSession, manager_id: str) -> Shelter | None:
        result = await session.execute(
            select(Shelter).where(Shelter.manager_id == manager_id).limit(1)
        )
        return result.scalar_one_or_none()


@lru_cache
def get_shelter_repository() -> ShelterRepository:
    return ShelterRepository()