from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .base_repository import BaseRepository
from src.models.shelter_model import Shelter, ShelterStatus
from typing import Optional
from functools import lru_cache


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
    ) -> list[Shelter]:
        query = select(Shelter)
        if city is not None:
            query = query.where(Shelter.city == city)
        if status is not None:
            query = query.where(Shelter.status == status)
        if wheelchair is not None:
            query = query.where(Shelter.is_wheelchair_accessible == wheelchair)

        offset = (page - 1) * limit
        query = query.offset(offset).limit(limit)
        result = await session.execute(query)
        return result.scalars().all()


@lru_cache
def get_shelter_repository() -> ShelterRepository:
    return ShelterRepository()
