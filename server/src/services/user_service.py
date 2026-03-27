from functools import lru_cache
from typing import Optional
import uuid

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from passlib.context import CryptContext
from sqlalchemy.exc import IntegrityError

from src.repositories.user_repository import UserRepository, get_user_repository
from src.repositories.shelter_repository import ShelterRepository, get_shelter_repository
from src.repositories.shelter_block_repository import ShelterBlockRepository, get_shelter_block_repository
from src.repositories.pledge_repository import PledgeRepository, get_pledge_repository
from src.repositories.need_repository import NeedRepository, get_need_repository
from src.models.need_model import Need
from src.models.pledge_model import PledgeStatus
from src.dto.user_dto import (
    UpdateProfileRequestDTO,
    UpdateProfileResponseDTO,
    BlockUserRequestDTO,
    BlockUserResponseDTO,
)

from src.database import async_session_maker
from src.exceptions import PermissionDeniedException, ShelterNotFoundException, UserNotFoundException
from src.models.user_model import UserRole
from src.services.notification_service import NotificationService, get_notification_service
from src.services import notification_messages as msgs


class UserService:
    def __init__(
        self,
        repo: Optional[UserRepository] = None,
        shelter_repo: Optional[ShelterRepository] = None,
        shelter_block_repo: Optional[ShelterBlockRepository] = None,
        pledge_repo: Optional[PledgeRepository] = None,
        need_repo: Optional[NeedRepository] = None,
        notification_service: Optional[NotificationService] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ):
        self.repo = repo or UserRepository()
        self.shelter_repo = shelter_repo or ShelterRepository()
        self.shelter_block_repo = shelter_block_repo or ShelterBlockRepository()
        self.pledge_repo = pledge_repo or PledgeRepository()
        self.need_repo = need_repo or NeedRepository()
        self.notification_service = notification_service or NotificationService()
        self.session_maker = session_maker or async_session_maker
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    async def _get_shelter_and_citizen_or_raise(
        self,
        session: AsyncSession,
        manager_id: uuid.UUID,
        user_id: uuid.UUID,
        denied_message: str,
    ) -> tuple[uuid.UUID, object, object]:
        shelter = await self.shelter_repo.get_by_manager_id(session, str(manager_id))
        if not shelter:
            raise ShelterNotFoundException()
        user = await self.repo.get_by_id(session, user_id)
        if not user:
            raise UserNotFoundException()
        if user.role != UserRole.CITIZEN:
            raise PermissionDeniedException(denied_message)
        return uuid.UUID(str(shelter.id)), user, shelter

    async def update_profile(
        self, user_id: uuid.UUID, data: UpdateProfileRequestDTO
    ) -> UpdateProfileResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                update_data = data.model_dump(exclude_unset=True)

                if "password" in update_data:
                    update_data["password_hash"] = self.pwd_context.hash(
                        update_data.pop("password")
                    )

                try:
                    user = await self.repo.update_profile(session, user_id, update_data)
                except IntegrityError:
                    raise PermissionDeniedException("Access denied")
                if not user:
                    raise PermissionDeniedException("Access denied")
                return UpdateProfileResponseDTO.model_validate(user)

    async def _cancel_active_pledges(
        self, session: AsyncSession, shelter_id: uuid.UUID, user_id: uuid.UUID
    ) -> None:
        active_pledges = await self.pledge_repo.get_pledges_for_citizen_at_shelter_by_status(
            session, shelter_id, user_id, PledgeStatus.ACTIVE
        )
        for pledge in active_pledges:
            await self.pledge_repo.set_status(session, uuid.UUID(pledge.id), PledgeStatus.CANCELLED)
            await self.need_repo.update(
                session,
                uuid.UUID(pledge.need_id),
                {"quantity_pledged": Need.quantity_pledged - pledge.quantity},
            )

    async def _cancel_pending_pledges(
        self, session: AsyncSession, shelter_id: uuid.UUID, user_id: uuid.UUID
    ) -> None:
        pending_pledges = await self.pledge_repo.get_pledges_for_citizen_at_shelter_by_status(
            session, shelter_id, user_id, PledgeStatus.PENDING
        )
        for pledge in pending_pledges:
            await self.pledge_repo.set_status(session, uuid.UUID(pledge.id), PledgeStatus.CANCELLED)

    async def _apply_block(
        self, session: AsyncSession, shelter_id: uuid.UUID, user_id: uuid.UUID
    ) -> None:
        await self.shelter_block_repo.block(session, shelter_id, user_id)
        await self._cancel_active_pledges(session, shelter_id, user_id)
        await self._cancel_pending_pledges(session, shelter_id, user_id)

    async def set_block_status(
        self, user_id: uuid.UUID, manager_id: uuid.UUID, data: BlockUserRequestDTO
    ) -> BlockUserResponseDTO:
        citizen_notification: tuple[str, str] | None = None
        manager_notification: tuple[str, str] | None = None

        async with self.session_maker() as session:
            async with session.begin():
                shelter_id, user, shelter = await self._get_shelter_and_citizen_or_raise(
                    session,
                    manager_id,
                    user_id,
                    "Block can only be applied to citizens",
                )
                manager_user = await self.repo.get_by_id(session, manager_id)

                if data.is_blocked:
                    await self._apply_block(session, shelter_id, user_id)
                    citizen_notification = (
                        user.phone_number,
                        msgs.citizen_blocked_citizen(shelter.name),
                    )
                    if manager_user is not None:
                        manager_notification = (
                            manager_user.phone_number,
                            msgs.citizen_blocked_manager(user.full_name, shelter.name),
                        )
                else:
                    await self.shelter_block_repo.unblock(session, shelter_id, user_id)
                    citizen_notification = (
                        user.phone_number,
                        msgs.citizen_unblocked_citizen(shelter.name),
                    )
                    if manager_user is not None:
                        manager_notification = (
                            manager_user.phone_number,
                            msgs.citizen_unblocked_manager(user.full_name, shelter.name),
                        )

                response = BlockUserResponseDTO.model_validate(user)

        if citizen_notification:
            await self.notification_service.send_whatsapp_message(*citizen_notification)
        if manager_notification:
            await self.notification_service.send_whatsapp_message(*manager_notification)

        return response


# ------------------------------
# Factory Function
# ------------------------------
@lru_cache
def get_user_service() -> UserService:
    return UserService(
        repo=get_user_repository(),
        shelter_repo=get_shelter_repository(),
        shelter_block_repo=get_shelter_block_repository(),
        pledge_repo=get_pledge_repository(),
        need_repo=get_need_repository(),
        notification_service=get_notification_service(),
    )
