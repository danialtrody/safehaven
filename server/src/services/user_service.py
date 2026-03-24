from functools import lru_cache
from typing import Optional
import uuid

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from passlib.context import CryptContext
from sqlalchemy.exc import IntegrityError

from src.repositories.user_repository import UserRepository, get_user_repository
from src.repositories.shelter_repository import ShelterRepository, get_shelter_repository
from src.repositories.shelter_block_repository import ShelterBlockRepository, get_shelter_block_repository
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

_NO_SHOW_BLOCK_THRESHOLD = 3


class UserService:
    def __init__(
        self,
        repo: Optional[UserRepository] = None,
        shelter_repo: Optional[ShelterRepository] = None,
        shelter_block_repo: Optional[ShelterBlockRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ):
        self.repo = repo or UserRepository()
        self.shelter_repo = shelter_repo or ShelterRepository()
        self.shelter_block_repo = shelter_block_repo or ShelterBlockRepository()
        self.session_maker = session_maker or async_session_maker
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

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

    async def set_block_status(
        self, user_id: uuid.UUID, manager_id: uuid.UUID, data: BlockUserRequestDTO
    ) -> BlockUserResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                shelter = await self.shelter_repo.get_by_manager_id(session, str(manager_id))
                if not shelter:
                    raise ShelterNotFoundException()
                user = await self.repo.get_by_id(session, user_id)
                if not user:
                    raise UserNotFoundException()
                shelter_id = uuid.UUID(str(shelter.id))
                if data.is_blocked:
                    await self.shelter_block_repo.block(session, shelter_id, user_id)
                else:
                    await self.shelter_block_repo.unblock(session, shelter_id, user_id)
                return BlockUserResponseDTO.model_validate(user)


    async def record_no_show(self, user_id: uuid.UUID, manager_id: uuid.UUID) -> RecordNoShowResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                shelter = await self.shelter_repo.get_by_manager_id(session, str(manager_id))
                if not shelter:
                    raise ShelterNotFoundException()
                shelter_id = uuid.UUID(str(shelter.id))
                user = await self.repo.get_by_id(session, user_id)
                if not user:
                    raise UserNotFoundException()
                if user.role != UserRole.CITIZEN:
                    raise PermissionDeniedException("No-show can only be recorded for citizens")

                already_blocked = await self.shelter_block_repo.is_blocked(session, shelter_id, user_id)
                if already_blocked:
                    raise PermissionDeniedException("Citizen is already blocked at this shelter")

                block_entry = await self.shelter_block_repo.increment_no_show(session, shelter_id, user_id)

                if block_entry.no_show_count >= _NO_SHOW_BLOCK_THRESHOLD:
                    await self.shelter_block_repo.block(session, shelter_id, user_id)

                return RecordNoShowResponseDTO.model_validate(user)


# ------------------------------
# Factory Function
# ------------------------------
@lru_cache
def get_user_service() -> UserService:
    return UserService(
        repo=get_user_repository(),
        shelter_repo=get_shelter_repository(),
        shelter_block_repo=get_shelter_block_repository(),
    )