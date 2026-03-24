from functools import lru_cache
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.repositories.need_repository import NeedRepository, get_need_repository
from src.repositories.shelter_repository import ShelterRepository, get_shelter_repository
from src.repositories.category_repository import CategoryRepository, get_category_repository
from src.models.need_model import Need, NeedPriority
from src.dto.need_dto import (
    CreateNeedRequestDTO,
    UpdateNeedRequestDTO,
    NeedCategoryResponseDTO,
    NeedResponseDTO,
    NeedsListResponseDTO,
)
from src.database import async_session_maker
from src.exceptions import (
    PermissionDeniedException,
    CategoryNotFoundException,
    ShelterNotFoundException,
    NeedNotFoundException,
)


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

    async def _get_shelter_or_raise(self, session: AsyncSession, shelter_id: UUID):
        shelter = await self.shelter_repo.get_by_id(session, shelter_id)
        if shelter is None:
            raise ShelterNotFoundException(f"Shelter with id {shelter_id} not found.")
        return shelter

    @staticmethod
    def _ensure_manager_owns_shelter(
        shelter,
        manager_id: UUID,
        denied_message: str,
    ) -> None:
        if shelter.manager_id != str(manager_id):
            raise PermissionDeniedException(denied_message)

    async def _validate_category_or_raise(self, session: AsyncSession, category_id: UUID) -> None:
        category = await self.category_repo.get_by_id(session, category_id)
        if category is None:
            raise CategoryNotFoundException("Category not found.")

    async def _get_need_in_shelter_or_raise(
        self,
        session: AsyncSession,
        need_id: UUID,
        shelter_id: UUID,
    ):
        need = await self.repo.get_by_id(session, need_id)
        if need is None or need.shelter_id != str(shelter_id):
            raise NeedNotFoundException(f"Need with id {need_id} not found.")
        return need

    async def create_need(self, shelter_id: UUID, manager_id: UUID, data: CreateNeedRequestDTO) -> NeedResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                shelter = await self._get_shelter_or_raise(session, shelter_id)
                self._ensure_manager_owns_shelter(
                    shelter,
                    manager_id,
                    "You can only add needs to shelters you manage.",
                )
                await self._validate_category_or_raise(session, data.category_id)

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
            await self._get_shelter_or_raise(session, shelter_id)
            needs, total = await self.repo.get_shelter_needs(
                session,
                shelter_id,
                category_ids=category_ids,
                priority=priority,
                page=page,
                limit=limit,
            )
            categories = await self.repo.get_shelter_need_categories(
                session,
                shelter_id,
            )
            return NeedsListResponseDTO(
                needs=[NeedResponseDTO.model_validate(need) for need in needs],
                categories=[
                    NeedCategoryResponseDTO.model_validate(category)
                    for category in categories
                ],
                page=page,
                limit=limit,
                total=total,
            )

    async def update_need(
        self,
        shelter_id: UUID,
        need_id: UUID,
        manager_id: UUID,
        data: UpdateNeedRequestDTO,
    ) -> NeedResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                shelter = await self._get_shelter_or_raise(session, shelter_id)
                self._ensure_manager_owns_shelter(
                    shelter,
                    manager_id,
                    "You can only update needs in shelters you manage.",
                )
                need = await self._get_need_in_shelter_or_raise(session, need_id, shelter_id)

                payload = data.model_dump(exclude_unset=True)
                if "category_id" in payload and payload["category_id"] is not None:
                    await self._validate_category_or_raise(session, payload["category_id"])
                    payload["category_id"] = str(payload["category_id"])

                if not payload:
                    return NeedResponseDTO.model_validate(need)

                updated = await self.repo.update(session, need_id, payload)
                if updated is None:
                    raise NeedNotFoundException(f"Need with id {need_id} not found.")
                return NeedResponseDTO.model_validate(updated)


# ------------------------------
# Factory Function
# ------------------------------
@lru_cache
def get_need_service() -> NeedService:
    return NeedService(
        repo=get_need_repository(),
        shelter_repo=get_shelter_repository(),
        category_repo=get_category_repository(),
    )
