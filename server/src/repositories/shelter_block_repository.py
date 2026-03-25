from functools import lru_cache
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from src.repositories.base_repository import BaseRepository
from src.models.shelter_block_model import ShelterBlock


class ShelterBlockRepository(BaseRepository[ShelterBlock]):
    def __init__(self):
        super().__init__(ShelterBlock)

    async def _get_or_create(
        self, session: AsyncSession, shelter_id: UUID, citizen_id: UUID
    ) -> ShelterBlock:
        result = await session.execute(
            select(ShelterBlock).where(
                ShelterBlock.shelter_id == str(shelter_id),
                ShelterBlock.citizen_id == str(citizen_id),
            )
        )
        entry = result.scalar_one_or_none()
        if entry is None:
            entry = ShelterBlock(
                shelter_id=str(shelter_id),
                citizen_id=str(citizen_id),
                no_show_count=0,
                is_blocked=False,
            )
            session.add(entry)
            await session.flush()
        return entry

    async def is_blocked(self, session: AsyncSession, shelter_id: UUID, citizen_id: UUID) -> bool:
        result = await session.execute(
            select(ShelterBlock).where(
                ShelterBlock.shelter_id == str(shelter_id),
                ShelterBlock.citizen_id == str(citizen_id),
            )
        )
        entry = result.scalar_one_or_none()
        return entry is not None and entry.is_blocked

    async def block(self, session: AsyncSession, shelter_id: UUID, citizen_id: UUID) -> ShelterBlock:
        entry = await self._get_or_create(session, shelter_id, citizen_id)
        entry.is_blocked = True
        await session.flush()
        return entry

    async def unblock(self, session: AsyncSession, shelter_id: UUID, citizen_id: UUID) -> ShelterBlock:
        entry = await self._get_or_create(session, shelter_id, citizen_id)
        entry.is_blocked = False
        entry.no_show_count = 0
        await session.flush()
        return entry

    async def increment_no_show(
        self, session: AsyncSession, shelter_id: UUID, citizen_id: UUID
    ) -> ShelterBlock:
        entry = await self._get_or_create(session, shelter_id, citizen_id)
        entry.no_show_count += 1
        await session.flush()
        return entry


@lru_cache
def get_shelter_block_repository() -> ShelterBlockRepository:
    return ShelterBlockRepository()
