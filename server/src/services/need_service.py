from functools import lru_cache
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.repositories.need_repository import NeedRepository, get_need_repository
from src.repositories.shelter_repository import ShelterRepository, get_shelter_repository
from src.repositories.category_repository import CategoryRepository, get_category_repository
from src.models.need_model import Need, NeedPriority
from src.models.user_model import UserRole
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
    NeedHasPledgesException,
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
            raise ShelterNotFoundException()
        return shelter

    @staticmethod
    def _ensure_manager_owns_shelter(
        shelter,
        manager_id: UUID,
        denied_message: str,
    ) -> None:
        if shelter.manager_id != str(manager_id):
            raise PermissionDeniedException(denied_message)

    async def _validate_category_or_raise(self, session: AsyncSession, category_id: UUID):
        category = await self.category_repo.get_by_id(session, category_id)
        if category is None:
            raise CategoryNotFoundException()
        return category

    async def _get_need_in_shelter_or_raise(
        self,
        session: AsyncSession,
        need_id: UUID,
        shelter_id: UUID,
    ):
        need = await self.repo.get_by_id(session, need_id)
        if need is None or need.shelter_id != str(shelter_id):
            raise NeedNotFoundException()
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
                category = await self._validate_category_or_raise(session, data.category_id)

                need = Need(
                    title=data.title,
                    description=data.description,
                    quantity_needed=data.quantity_needed,
                    current_quantity=data.current_quantity,
                    priority=data.priority,
                    category=category,
                    shelter=shelter,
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
        current_user_id: Optional[UUID] = None,
        current_user_role: Optional[UserRole] = None,
    ) -> NeedsListResponseDTO:
        async with self.session_maker() as session:
            shelter = await self._get_shelter_or_raise(session, shelter_id)
            is_shelter_manager = (
                current_user_role == UserRole.MANAGER
                and current_user_id is not None
                and shelter.manager_id == str(current_user_id)
            )
            only_not_full = not is_shelter_manager
            needs, total = await self.repo.get_shelter_needs(
                session,
                shelter_id,
                category_ids=category_ids,
                priority=priority,
                page=page,
                limit=limit,
                only_not_full=only_not_full,
            )
            categories = await self.repo.get_shelter_need_categories(
                session,
                shelter_id,
                only_not_full=only_not_full,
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
                    raise NeedNotFoundException()
                return NeedResponseDTO.model_validate(updated)

    async def delete_need(self, shelter_id: UUID, need_id: UUID, manager_id: UUID) -> None:
        async with self.session_maker() as session:
            async with session.begin():
                shelter = await self._get_shelter_or_raise(session, shelter_id)
                self._ensure_manager_owns_shelter(
                    shelter,
                    manager_id,
                    "You can only delete needs in shelters you manage.",
                )
                outcome = await self.repo.delete_need_if_no_pledges(session, shelter_id, need_id)
                if outcome == "not_found":
                    raise NeedNotFoundException()
                if outcome == "has_pledges":
                    raise NeedHasPledgesException("Cannot delete a need that has pledges.")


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
