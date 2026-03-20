from typing import Optional
from uuid import UUID
from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.repositories.need_repository import NeedRepository, get_need_repository
from src.repositories.user_repository import UserRepository, get_user_repository
from src.repositories.shelter_repository import ShelterRepository, get_shelter_repository
from src.repositories.category_repository import CategoryRepository, get_category_repository
from src.models.need_model import Need
from src.models.user_model import UserRole
from src.dto.need_dto import CreateNeedRequestDTO, NeedResponseDTO
from src.database import async_session_maker
from src.exceptions import PermissionDeniedException


class NeedService:
    def __init__(
        self,
        repo: Optional[NeedRepository] = None,
        user_repo: Optional[UserRepository] = None,
        shelter_repo: Optional[ShelterRepository] = None,
        category_repo: Optional[CategoryRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ):
        self.repo = repo or NeedRepository()
        self.user_repo = user_repo or UserRepository()
        self.shelter_repo = shelter_repo or ShelterRepository()
        self.category_repo = category_repo or CategoryRepository()
        self.session_maker = session_maker or async_session_maker

    async def create_need(self, shelter_id: UUID, manager_id: UUID, data: CreateNeedRequestDTO) -> NeedResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                user = await self.user_repo.get_by_id(session, manager_id)
                if user is None or user.role != UserRole.MANAGER:
                    raise PermissionDeniedException("Only managers can create needs.")
                shelter = await self.shelter_repo.get_by_id(session, shelter_id)
                if shelter is None:
                    raise PermissionDeniedException("Shelter not found.")
                if shelter.manager_id != str(manager_id):
                    raise PermissionDeniedException(
                        "You can only add needs to shelters you manage."
                    )
                category = await self.category_repo.get_by_id(session, data.category_id)
                if category is None:
                    raise PermissionDeniedException("Category not found.")

                need = Need(
                    title=data.title,
                    description=data.description,
                    category_id=str(data.category_id),
                    quantity_needed=data.quantity_needed,
                    current_quantity=data.current_quantity,
                    priority=data.priority,
                    shelter_id=str(shelter_id),
                )
                created = await self.repo.create(session, need)
                return NeedResponseDTO.model_validate(created)


# ------------------------------
# Factory Function
# ------------------------------
@lru_cache
def get_need_service() -> NeedService:
    return NeedService(
        repo=get_need_repository(),
        user_repo=get_user_repository(),
        shelter_repo=get_shelter_repository(),
        category_repo=get_category_repository(),
    )
