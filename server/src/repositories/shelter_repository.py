from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .base_repository import BaseRepository
from src.models.shelter_model import Shelter, ShelterStatus
from typing import Optional
import uuid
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
    ) -> list[Shelter]:
        query = select(Shelter)
        if city is not None:
            query = query.where(Shelter.city == city)
        if status is not None:
            query = query.where(Shelter.status == status)
        if wheelchair is not None:
            query = query.where(Shelter.is_wheelchair_accessible == wheelchair)
        result = await session.execute(query)
        return result.scalars().all()

    async def get_shelter_by_id(self, session: AsyncSession, shelter_id: uuid.UUID) -> Shelter | None:
        return await self.get_by_id(session, shelter_id)


@lru_cache
def get_shelter_repository() -> ShelterRepository:
    return ShelterRepository()
