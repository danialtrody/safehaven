from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.repositories.need_repository import NeedRepository, get_need_repository
from src.repositories.shelter_repository import ShelterRepository, get_shelter_repository
from src.repositories.category_repository import CategoryRepository, get_category_repository
from src.models.need_model import Need, NeedPriority
from src.dto.need_dto import CreateNeedRequestDTO, NeedResponseDTO, NeedsListResponseDTO
from src.database import async_session_maker
from src.exceptions import PermissionDeniedException, CategoryNotFoundException, ShelterNotFoundException


class NeedService:
    def __init__(
        self,
        repo: Optional[NeedRepository] = None,
        shelter_repo: Optional[ShelterRepository] = None,
        category_repo: Optional[CategoryRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ):
        self.repo = repo or NeedRepository()
        self.shelter_repo = shelter_repo or ShelterRepository()
        self.category_repo = category_repo or CategoryRepository()
        self.session_maker = session_maker or async_session_maker

    async def create_need(self, shelter_id: UUID, manager_id: UUID, data: CreateNeedRequestDTO) -> NeedResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                shelter = await self.shelter_repo.get_by_id(session, shelter_id)
                if shelter is None:
                    raise PermissionDeniedException("Only Manager can create a need for a shelter.")
                if shelter.manager_id != str(manager_id):
                    raise PermissionDeniedException(
                        "You can only add needs to shelters you manage."
                    )
                category = await self.category_repo.get_by_id(session, data.category_id)
                if category is None:
                    raise CategoryNotFoundException("Category not found.")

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

    async def get_shelter_needs(
        self,
        shelter_id: UUID,
        category_ids: Optional[list[UUID]] = None,
        priority: Optional[NeedPriority] = None,
        page: int = 1,
        limit: int = 20,
    ) -> NeedsListResponseDTO:
        async with self.session_maker() as session:
            shelter = await self.shelter_repo.get_by_id(session, shelter_id)
            if shelter is None:
                raise ShelterNotFoundException(f"Shelter with id {shelter_id} not found.")
            total = await self.repo.count_by_shelter_id(
                session,
                shelter_id,
                category_ids=category_ids,
                priority=priority,
            )
            needs = await self.repo.get_by_shelter_id(
                session,
                shelter_id,
                category_ids=category_ids,
                priority=priority,
                page=page,
                limit=limit,
            )
            return NeedsListResponseDTO(
                needs=[NeedResponseDTO.model_validate(need) for need in needs],
                page=page,
                limit=limit,
                total=total,
            )


# ------------------------------
# Factory Function
# ------------------------------
def get_need_service() -> NeedService:
    return NeedService(
        repo=get_need_repository(),
        shelter_repo=get_shelter_repository(),
        category_repo=get_category_repository(),
    )
