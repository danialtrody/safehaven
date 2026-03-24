import uuid
from functools import lru_cache

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories.base_repository import BaseRepository
from src.models.pledge_model import Pledge, PledgeStatus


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


@lru_cache
def get_pledge_repository() -> PledgeRepository:
    return PledgeRepository()
