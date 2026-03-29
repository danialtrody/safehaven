from functools import lru_cache
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.repositories.need_repository import NeedRepository, get_need_repository
from src.repositories.shelter_repository import ShelterRepository, get_shelter_repository
from src.repositories.category_repository import CategoryRepository, get_category_repository
from src.repositories.pledge_repository import PledgeRepository, get_pledge_repository
from src.repositories.user_repository import UserRepository, get_user_repository
from src.models.need_model import Need, NeedPriority
from src.models.shelter_model import Shelter
from src.models.pledge_model import Pledge, PledgeStatus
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
from src.services.notification_service import NotificationService, get_notification_service
from src.services import notification_messages as msgs


class NeedService:
    def __init__(
        self,
        repo: Optional[NeedRepository] = None,
        shelter_repo: Optional[ShelterRepository] = None,
        category_repo: Optional[CategoryRepository] = None,
        pledge_repo: Optional[PledgeRepository] = None,
        user_repo: Optional[UserRepository] = None,
        notification_service: Optional[NotificationService] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ):
        self.repo = repo or NeedRepository()
        self.shelter_repo = shelter_repo or ShelterRepository()
        self.category_repo = category_repo or CategoryRepository()
        self.pledge_repo = pledge_repo or PledgeRepository()
        self.user_repo = user_repo or UserRepository()
        self.notification_service = notification_service or NotificationService()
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
                if await self.repo.title_exists_in_shelter(session, shelter_id, data.title):
                    raise NeedAlreadyExistsException(f"A need with the title '{data.title}' already exists in this shelter.")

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

    async def _auto_approve_pending_if_fits(
        self,
        session: AsyncSession,
        need: Need,
        need_id: UUID,
        shelter: Shelter,
    ) -> tuple[Need, list[tuple[str, str]]]:
        """Approve as much of the PENDING overflow pledge as the new remaining capacity allows.
        - Full fit  (remaining >= pending.quantity): PENDING → ACTIVE.
        - Partial fit (0 < remaining < pending.quantity): create ACTIVE(remaining),
          reduce PENDING quantity by that amount.
        Returns (updated_need, notifications)."""
        notifications: list[tuple[str, str]] = []
        remaining = need.quantity_needed - need.current_quantity - need.quantity_pledged
        pending = await self.pledge_repo.get_pending_pledge_for_need(session, UUID(need.id))

        if pending is None or remaining <= 0:
            return need, notifications

        need_title = need.title
        approved_quantity = min(remaining, pending.quantity)

        if remaining >= pending.quantity:
            # Full approve — flip status in place
            await self.pledge_repo.set_status(session, UUID(pending.id), PledgeStatus.ACTIVE)
        else:
            # Partial approve — reduce pending, create a new ACTIVE pledge
            await self.pledge_repo.update(
                session, UUID(pending.id), {"quantity": pending.quantity - remaining}
            )
            await self.pledge_repo.create(
                session,
                Pledge(
                    citizen_id=pending.citizen_id,
                    need_id=pending.need_id,
                    shelter_id=need.shelter_id,
                    quantity=remaining,
                    deadline=pending.deadline,
                    status=PledgeStatus.ACTIVE,
                ),
            )

        need = await self.repo.update(
            session, need_id, {"quantity_pledged": Need.quantity_pledged + approved_quantity}
        )

        citizen = await self.user_repo.get_by_id(session, UUID(pending.citizen_id))
        manager = await self.user_repo.get_by_id(session, UUID(shelter.manager_id))

        if citizen:
            msg = msgs.pledge_status_citizen(PledgeStatus.ACTIVE, need_title, shelter.name, approved_quantity)
            if msg:
                notifications.append((citizen.phone_number, msg))
        if manager and citizen:
            msg = msgs.pledge_status_manager(PledgeStatus.ACTIVE, citizen.full_name, need_title, approved_quantity)
            if msg:
                notifications.append((manager.phone_number, msg))

        return need, notifications

    async def update_need(
        self,
        shelter_id: UUID,
        need_id: UUID,
        manager_id: UUID,
        data: UpdateNeedRequestDTO,
    ) -> NeedResponseDTO:
        notifications: list[tuple[str, str]] = []

        async with self.session_maker() as session:
            async with session.begin():
                shelter = await get_shelter_or_raise(session, self.shelter_repo, shelter_id)
                ensure_manager_owns_shelter(
                    shelter,
                    manager_id,
                    "You can only update needs in shelters you manage.",
                )
                need = await get_need_in_shelter_or_raise(
                    session, self.repo, shelter_id, need_id, for_update=True
                )

                payload = data.model_dump(exclude_unset=True)
                if "title" in payload and await self.repo.title_exists_in_shelter(session, shelter_id, payload["title"], exclude_id=need_id):
                    raise NeedAlreadyExistsException(f"A need with the title '{payload['title']}' already exists in this shelter.")
                if "category_id" in payload and payload["category_id"] is not None:
                    await self._validate_category_or_raise(session, payload["category_id"])
                    payload["category_id"] = str(payload["category_id"])

                if not payload:
                    return NeedResponseDTO.model_validate(need)

                updated = await self.repo.update(session, need_id, payload)
                if updated is None:
                    raise NeedNotFoundException()

                if "quantity_needed" in payload or "current_quantity" in payload:
                    updated, notifications = await self._auto_approve_pending_if_fits(
                        session, updated, need_id, shelter
                    )

        for phone, msg in notifications:
            await self.notification_service.send_whatsapp_message(phone, msg)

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
        pledge_repo=get_pledge_repository(),
        user_repo=get_user_repository(),
        notification_service=get_notification_service(),
    )
