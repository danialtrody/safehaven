import uuid
from functools import lru_cache
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories.base_repository import BaseRepository
from src.models.category_model import Category
from src.models.need_model import Need, NeedPriority


class NeedRepository(BaseRepository[Need]):
    def __init__(self):
        super().__init__(Need)


    async def get_by_id_for_update(self, session: AsyncSession, id: uuid.UUID) -> Need | None:
        result = await session.execute(
            select(Need).where(Need.id == str(id)).with_for_update()
        )
        return result.scalar_one_or_none()
    
    def _shelter_need_conditions(
        self,
        shelter_id: uuid.UUID,
        category_ids: Optional[list[uuid.UUID]] = None,
        priority: Optional[NeedPriority] = None,
    ) -> list:
        conds = [Need.shelter_id == str(shelter_id)]
        if category_ids:
            conds.append(Need.category_id.in_([str(cid) for cid in category_ids]))
        if priority is not None:
            conds.append(Need.priority == priority)
        return conds

    async def get_shelter_needs(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        category_ids: Optional[list[uuid.UUID]] = None,
        priority: Optional[NeedPriority] = None,
        page: int = 1,
        limit: int = 20,
    ) -> tuple[list[Need], int]:
        conds = self._shelter_need_conditions(shelter_id, category_ids, priority)
        total = await self.count(session, *conds)
        query = select(Need).where(*conds).order_by(Need.created_at.desc())
        offset = (page - 1) * limit
        result = await session.execute(query.offset(offset).limit(limit))
        return list(result.scalars().all()), total

    async def get_shelter_need_categories(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
    ) -> list[Category]:
        query = (
            select(Category)
            .join(Need, Need.category_id == Category.id)
            .where(Need.shelter_id == str(shelter_id))
            .order_by(Category.name.asc())
            .distinct()
        )
        result = await session.execute(query)
        return list(result.scalars().all())

    async def get_need_ids_by_shelter_id(
        self,
        session: AsyncSession,
        shelter_id: str,
    ) -> list[str]:
        result = await session.execute(
            select(Need.id).where(Need.shelter_id == shelter_id)
        )
        return list(result.scalars().all())


@lru_cache
def get_need_repository() -> NeedRepository:
    return NeedRepository()
