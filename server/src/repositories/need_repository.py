import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories.base_repository import BaseRepository
from src.models.need_model import Need, NeedPriority


class NeedRepository(BaseRepository[Need]):
    def __init__(self):
        super().__init__(Need)

    def _apply_shelter_need_filters(
        self,
        stmt,
        shelter_id: uuid.UUID,
        category_ids: Optional[list[uuid.UUID]] = None,
        priority: Optional[NeedPriority] = None,
    ):
        stmt = stmt.where(Need.shelter_id == str(shelter_id))
        if category_ids:
            stmt = stmt.where(Need.category_id.in_([str(cid) for cid in category_ids]))
        if priority is not None:
            stmt = stmt.where(Need.priority == priority)
        return stmt

    async def count_by_shelter_id(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        category_ids: Optional[list[uuid.UUID]] = None,
        priority: Optional[NeedPriority] = None,
    ) -> int:
        stmt = select(func.count()).select_from(Need)
        stmt = self._apply_shelter_need_filters(
            stmt, shelter_id, category_ids, priority
        )
        result = await session.execute(stmt)
        return int(result.scalar_one())

    async def get_by_shelter_id(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        category_ids: Optional[list[uuid.UUID]] = None,
        priority: Optional[NeedPriority] = None,
        page: int = 1,
        limit: int = 20,
    ) -> list[Need]:
        query = select(Need)
        query = self._apply_shelter_need_filters(
            query, shelter_id, category_ids, priority
        )
        offset = (page - 1) * limit
        query = query.offset(offset).limit(limit)
        result = await session.execute(query)
        return list(result.scalars().all())


def get_need_repository() -> NeedRepository:
    return NeedRepository()
