import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories.base_repository import BaseRepository
from src.models.need_model import Need, NeedPriority


class NeedRepository(BaseRepository[Need]):
    def __init__(self):
        super().__init__(Need)

    async def get_by_shelter_id(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        category_ids: Optional[list[uuid.UUID]] = None,
        priority: Optional[NeedPriority] = None,
        page: int = 1,
        limit: int = 20,
    ) -> list[Need]:
        query = select(Need).where(Need.shelter_id == str(shelter_id))
        if category_ids:
            query = query.where(Need.category_id.in_([str(cid) for cid in category_ids]))
        if priority is not None:
            query = query.where(Need.priority == priority)

        offset = (page - 1) * limit
        query = query.offset(offset).limit(limit)
        result = await session.execute(query)
        return list(result.scalars().all())


def get_need_repository() -> NeedRepository:
    return NeedRepository()
