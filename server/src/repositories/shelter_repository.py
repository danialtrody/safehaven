from functools import lru_cache
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from .base_repository import BaseRepository
from src.models.shelter_model import Shelter, ShelterStatus
from typing import Optional


class ShelterRepository(BaseRepository[Shelter]):
    def __init__(self):
        super().__init__(Shelter)

    async def get_all_shelters(
        self,
        session: AsyncSession,
        city: Optional[str] = None,
        status: Optional[ShelterStatus] = None,
        wheelchair: Optional[bool] = None,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[list[Shelter], int]:
        query = select(Shelter)
        if city is not None:
            query = query.where(Shelter.city.ilike(f"%{city}%"))
        if status is not None:
            query = query.where(Shelter.status == status)
        if wheelchair is not None:
            query = query.where(Shelter.is_wheelchair_accessible == wheelchair)

        total = await session.scalar(select(func.count()).select_from(query.subquery()))

        offset = (page - 1) * limit
        result = await session.execute(query.offset(offset).limit(limit))
        return result.scalars().all(), total


@lru_cache
def get_shelter_repository() -> ShelterRepository:
    return ShelterRepository()