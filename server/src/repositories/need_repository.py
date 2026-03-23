from functools import lru_cache
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories.base_repository import BaseRepository
from src.models.need_model import Need


class NeedRepository(BaseRepository[Need]):
    def __init__(self):
        super().__init__(Need)

    async def get_by_id_for_update(self, session: AsyncSession, id: uuid.UUID) -> Need | None:
        result = await session.execute(
            select(Need).where(Need.id == str(id)).with_for_update()
        )
        return result.scalar_one_or_none()


@lru_cache
def get_need_repository() -> NeedRepository:
    return NeedRepository()
