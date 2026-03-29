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
    CategoryNotFoundException,
    NeedAlreadyExistsException,
    NeedNotFoundException,
    NeedHasPledgesException,
)
from src.services.domain_guards import (
    ensure_manager_owns_shelter,
    get_need_in_shelter_or_raise,
    get_shelter_or_raise,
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

    async def _validate_category_or_raise(self, session: AsyncSession, category_id: UUID):
        category = await self.category_repo.get_by_id(session, category_id)
        if category is None:
            raise CategoryNotFoundException()
        return category

    async def create_need(self, shelter_id: UUID, manager_id: UUID, data: CreateNeedRequestDTO) -> NeedResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                shelter = await get_shelter_or_raise(session, self.shelter_repo, shelter_id)
                ensure_manager_owns_shelter(
                    shelter,
                    manager_id,
                    "You can only add needs to shelters you manage.",
                )
                category = await self._validate_category_or_raise(session, data.category_id)

                existing = await self.repo.get_by_title_in_shelter(session, shelter_id, data.title)
                if existing is not None:
                    raise NeedAlreadyExistsException(f"A need with the title '{data.title}' already exists in this shelter.")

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
            shelter = await get_shelter_or_raise(session, self.shelter_repo, shelter_id)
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
                shelter = await get_shelter_or_raise(session, self.shelter_repo, shelter_id)
                ensure_manager_owns_shelter(
                    shelter,
                    manager_id,
                    "You can only update needs in shelters you manage.",
                )
                need = await get_need_in_shelter_or_raise(
                    session, self.repo, shelter_id, need_id, for_update=False
                )

                payload = data.model_dump(exclude_unset=True)
                if "title" in payload:
                    existing = await self.repo.get_by_title_in_shelter(session, shelter_id, payload["title"], exclude_id=need_id)
                    if existing is not None:
                        raise NeedAlreadyExistsException(f"A need with the title '{payload['title']}' already exists in this shelter.")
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
                shelter = await get_shelter_or_raise(session, self.shelter_repo, shelter_id)
                ensure_manager_owns_shelter(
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
