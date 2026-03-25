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
    RecordNoShowResponseDTO,
)

from src.database import async_session_maker
from src.exceptions import PermissionDeniedException, ShelterNotFoundException, UserNotFoundException
from src.models.user_model import UserRole


class UserService:
    def __init__(
        self,
        repo: Optional[UserRepository] = None,
        shelter_repo: Optional[ShelterRepository] = None,
        shelter_block_repo: Optional[ShelterBlockRepository] = None,
        pledge_repo: Optional[PledgeRepository] = None,
        need_repo: Optional[NeedRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ):
        self.repo = repo or UserRepository()
        self.shelter_repo = shelter_repo or ShelterRepository()
        self.shelter_block_repo = shelter_block_repo or ShelterBlockRepository()
        self.pledge_repo = pledge_repo or PledgeRepository()
        self.need_repo = need_repo or NeedRepository()
        self.session_maker = session_maker or async_session_maker
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    async def _get_shelter_and_citizen_or_raise(
        self,
        session: AsyncSession,
        manager_id: uuid.UUID,
        user_id: uuid.UUID,
        denied_message: str,
    ) -> tuple[uuid.UUID, object]:
        shelter = await self.shelter_repo.get_by_manager_id(session, str(manager_id))
        if not shelter:
            raise ShelterNotFoundException()
        user = await self.repo.get_by_id(session, user_id)
        if not user:
            raise UserNotFoundException()
        if user.role != UserRole.CITIZEN:
            raise PermissionDeniedException(denied_message)
        return uuid.UUID(str(shelter.id)), user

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

    # async def _get_manager_shelter_id(self, session: AsyncSession, manager_id: uuid.UUID) -> uuid.UUID:
    #     shelter = await self.shelter_repo.get_by_manager_id(session, str(manager_id))
    #     if not shelter:
    #         raise ShelterNotFoundException()
    #     return uuid.UUID(str(shelter.id))

    # async def _validate_citizen(self, session: AsyncSession, user_id: uuid.UUID):
    #     user = await self.repo.get_by_id(session, user_id)
    #     if not user:
    #         raise UserNotFoundException()
    #     if user.role != UserRole.CITIZEN:
    #         raise PermissionDeniedException("Block can only be applied to citizens")
    #     return user

    async def _expire_active_pledges(
        self, session: AsyncSession, shelter_id: uuid.UUID, user_id: uuid.UUID
    ) -> None:
        active_pledges = await self.pledge_repo.get_pledges_for_citizen_at_shelter_by_status(
            session, shelter_id, user_id, PledgeStatus.ACTIVE
        )
        for pledge in active_pledges:
            await self.pledge_repo.set_status(session, uuid.UUID(pledge.id), PledgeStatus.EXPIRED)
            await self.need_repo.update(
                session,
                uuid.UUID(pledge.need_id),
                {"quantity_pledged": Need.quantity_pledged - pledge.quantity},
            )
            await self.shelter_block_repo.increment_no_show(session, shelter_id, user_id)

    async def _expire_pending_pledges(
        self, session: AsyncSession, shelter_id: uuid.UUID, user_id: uuid.UUID
    ) -> None:
        pending_pledges = await self.pledge_repo.get_pledges_for_citizen_at_shelter_by_status(
            session, shelter_id, user_id, PledgeStatus.PENDING
        )
        for pledge in pending_pledges:
            await self.pledge_repo.set_status(session, uuid.UUID(pledge.id), PledgeStatus.EXPIRED)

    async def _apply_block(
        self, session: AsyncSession, shelter_id: uuid.UUID, user_id: uuid.UUID
    ) -> None:
        await self.shelter_block_repo.block(session, shelter_id, user_id)
        await self._expire_active_pledges(session, shelter_id, user_id)
        await self._expire_pending_pledges(session, shelter_id, user_id)

    async def set_block_status(
        self, user_id: uuid.UUID, manager_id: uuid.UUID, data: BlockUserRequestDTO
    ) -> BlockUserResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                shelter_id, user = await self._get_shelter_and_citizen_or_raise(
                    session,
                    manager_id,
                    user_id,
                    "Block can only be applied to citizens",
                )
                if data.is_blocked:
                    await self._apply_block(session, shelter_id, user_id)
                else:
                    await self.shelter_block_repo.unblock(session, shelter_id, user_id)
                return BlockUserResponseDTO.model_validate(user)


    async def record_no_show(self, user_id: uuid.UUID, manager_id: uuid.UUID) -> RecordNoShowResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                shelter_id, user = await self._get_shelter_and_citizen_or_raise(
                    session,
                    manager_id,
                    user_id,
                    "No-show can only be recorded for citizens",
                )

                block_entry = await self.shelter_block_repo.increment_no_show(session, shelter_id, user_id)

                return RecordNoShowResponseDTO(
                    id=uuid.UUID(str(user.id)),
                    full_name=user.full_name,
                    phone_number=user.phone_number,
                    no_show_count=block_entry.no_show_count,
                )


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
    )
