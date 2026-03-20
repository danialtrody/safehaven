from typing import Optional
from uuid import UUID
from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.repositories.category_repository import CategoryRepository, get_category_repository
from src.repositories.user_repository import UserRepository, get_user_repository
from src.models.category_model import Category
from src.models.user_model import UserRole
from src.dto.category_dto import CreateCategoryRequestDTO, CategoryResponseDTO
from src.database import async_session_maker
from src.exceptions import PermissionDeniedException, CategoryAlreadyExistsException


class CategoryService:
    def __init__(
        self,
        repo: Optional[CategoryRepository] = None,
        user_repo: Optional[UserRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ):
        self.repo = repo or CategoryRepository()
        self.user_repo = user_repo or UserRepository()
        self.session_maker = session_maker or async_session_maker

    async def create_category(self, data: CreateCategoryRequestDTO, manager_id: UUID) -> CategoryResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                user = await self.user_repo.get_by_id(session, manager_id)
                if user is None or user.role != UserRole.MANAGER:
                    raise PermissionDeniedException("Only managers can create categories.")
                existing_category = await self.repo.get_by_name(session, data.name)
                if existing_category is not None:
                    raise CategoryAlreadyExistsException("Category already exists.")
                category = Category(name=data.name)
                created = await self.repo.create(session, category)
                return CategoryResponseDTO.model_validate(created)


# ------------------------------
# Factory Function
# ------------------------------
@lru_cache
def get_category_service() -> CategoryService:
    return CategoryService(
        repo=get_category_repository(),
        user_repo=get_user_repository(),
    )
