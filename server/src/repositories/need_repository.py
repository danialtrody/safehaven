import uuid
from functools import lru_cache
from typing import Literal, Optional

from sqlalchemy import delete, exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories.base_repository import BaseRepository
from src.models.category_model import Category
from src.models.need_model import Need, NeedPriority
from src.models.pledge_model import Pledge


class NeedRepository(BaseRepository[Need]):
    def __init__(self):
        super().__init__(Need)

    @staticmethod
    def _need_is_not_full():
        """SQL predicate: need still has unmet quantity (aligned list vs category facet)."""
        return Need.quantity_needed > (Need.current_quantity + Need.quantity_pledged)

    async def title_exists_in_shelter(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        title: str,
        exclude_id: uuid.UUID | None = None,
    ) -> bool:
        conds = [Need.shelter_id == str(shelter_id), Need.title == title]
        if exclude_id is not None:
            conds.append(Need.id != str(exclude_id))
        result = await session.execute(select(Need.id).where(*conds).limit(1))
        return result.scalar_one_or_none() is not None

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
        only_not_full: bool = False,
    ) -> list:
        conds = [Need.shelter_id == str(shelter_id)]
        if category_ids:
            conds.append(Need.category_id.in_([str(cid) for cid in category_ids]))
        if priority is not None:
            conds.append(Need.priority == priority)
        if only_not_full:
            conds.append(self._need_is_not_full())
        return conds

    async def get_shelter_needs(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        category_ids: Optional[list[uuid.UUID]] = None,
        priority: Optional[NeedPriority] = None,
        page: int = 1,
        limit: int = 20,
        only_not_full: bool = False,
    ) -> tuple[list[Need], int]:
        conds = self._shelter_need_conditions(shelter_id, category_ids, priority, only_not_full)
        total = await self.count(session, *conds)
        query = select(Need).where(*conds).order_by(Need.created_at.desc())
        offset = (page - 1) * limit
        result = await session.execute(query.offset(offset).limit(limit))
        return list(result.scalars().all()), total

    async def get_shelter_need_categories(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        only_not_full: bool = False,
    ) -> list[Category]:
        conds = [Need.shelter_id == str(shelter_id)]
        if only_not_full:
            conds.append(self._need_is_not_full())
        query = (
            select(Category)
            .join(Need, Need.category_id == Category.id)
            .where(*conds)
            .order_by(Category.name.asc())
            .distinct()
        )
        result = await session.execute(query)
        return list(result.scalars().all())

    async def delete_need_if_no_pledges(
        self,
        session: AsyncSession,
        shelter_id: uuid.UUID,
        need_id: uuid.UUID,
    ) -> Literal["deleted", "not_found", "has_pledges"]:
        """Hard-delete the need only if no row exists in pledges for this need_id.

        Uses a single DELETE ... WHERE NOT EXISTS (subquery); if no row was removed,
        distinguishes missing/wrong shelter from blocked-by-pledges with one SELECT.
        """
        pledge_exists = exists(
            select(Pledge.id).where(Pledge.need_id == str(need_id))
        )
        delete_stmt = (
            delete(Need)
            .where(
                Need.id == str(need_id),
                Need.shelter_id == str(shelter_id),
                ~pledge_exists,
            )
        )
        result = await session.execute(delete_stmt)
        await session.flush()
        if result.rowcount > 0:
            return "deleted"

        still_there = await session.execute(
            select(Need.id).where(
                Need.id == str(need_id),
                Need.shelter_id == str(shelter_id),
            )
        )
        if still_there.scalar_one_or_none() is None:
            return "not_found"
        return "has_pledges"


@lru_cache
def get_need_repository() -> NeedRepository:
    return NeedRepository()
