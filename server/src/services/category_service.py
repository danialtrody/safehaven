from functools import lru_cache
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.repositories.category_repository import CategoryRepository, get_category_repository
from src.models.category_model import Category
from src.dto.category_dto import (
    CreateCategoryRequestDTO,
    CategoryResponseDTO,
    CategoriesListResponseDTO,
)
from src.database import async_session_maker
from src.exceptions import CategoryAlreadyExistsException


class CategoryService:
    def __init__(
        self,
        repo: Optional[CategoryRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ):
        self.repo = repo or CategoryRepository()
        self.session_maker = session_maker or async_session_maker

    async def create_category(self, data: CreateCategoryRequestDTO) -> CategoryResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                existing_category = await self.repo.get_by_name(session, data.name)
                if existing_category is not None:
                    raise CategoryAlreadyExistsException("Category already exists.")
                category = Category(name=data.name)
                created = await self.repo.create(session, category)
                return CategoryResponseDTO.model_validate(created)

    async def get_categories(
        self,
        page: int = 1,
        limit: int = 20,
    ) -> CategoriesListResponseDTO:
        async with self.session_maker() as session:
            total = await self.repo.count(session)
            categories = await self.repo.get_all_categories(
                session, page=page, limit=limit
            )
            return CategoriesListResponseDTO(
                categories=[
                    CategoryResponseDTO.model_validate(c) for c in categories
                ],
                page=page,
                limit=limit,
                total=total,
            )


# ------------------------------
# Factory Function
# ------------------------------
@lru_cache
def get_category_service() -> CategoryService:
    return CategoryService(repo=get_category_repository())
