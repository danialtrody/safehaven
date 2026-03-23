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


@lru_cache
def get_category_repository() -> CategoryRepository:
    return CategoryRepository()
