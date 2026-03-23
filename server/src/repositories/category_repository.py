from functools import lru_cache
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from src.repositories.base_repository import BaseRepository
from src.models.category_model import Category


class CategoryRepository(BaseRepository[Category]):
    def __init__(self):
        super().__init__(Category)

    async def get_by_name(self, session: AsyncSession, name: str) -> Category | None:
        result = await session.execute(select(Category).where(func.lower(Category.name) == name.lower()))
        return result.scalar_one_or_none()

    async def get_all_categories(
        self,
        session: AsyncSession,
        page: int = 1,
        limit: int = 20,
    ) -> list[Category]:
        query = select(Category).order_by(Category.name.asc())
        offset = (page - 1) * limit
        query = query.offset(offset).limit(limit)
        result = await session.execute(query)
        return list(result.scalars().all())



@lru_cache
def get_category_repository() -> CategoryRepository:
    return CategoryRepository()
