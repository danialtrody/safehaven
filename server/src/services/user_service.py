from functools import lru_cache
from typing import Optional
import uuid

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from passlib.context import CryptContext
from sqlalchemy.exc import IntegrityError

from src.repositories.user_repository import UserRepository, get_user_repository
from src.dto.user_dto import (
    UpdateProfileRequestDTO,
    UpdateProfileResponseDTO,
    BlockUserRequestDTO,
    BlockUserResponseDTO,
    RecordNoShowResponseDTO,
)

from src.database import async_session_maker
from src.exceptions import PermissionDeniedException, UserNotFoundException
from src.models.user_model import UserRole

_NO_SHOW_BLOCK_THRESHOLD = 3


class UserService:
    def __init__(
        self,
        repo: Optional[UserRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ):
        self.repo = repo or UserRepository()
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
        self, user_id: uuid.UUID, data: BlockUserRequestDTO
    ) -> BlockUserResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                update_data: dict = {"is_blocked": data.is_blocked}
                if not data.is_blocked:
                    update_data["no_show_count"] = 0
                user = await self.repo.set_block_status(session, user_id, update_data)
                if not user:
                    raise UserNotFoundException("User not found")
                return BlockUserResponseDTO.model_validate(user)


    async def record_no_show(self, user_id: uuid.UUID) -> RecordNoShowResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                user = await self.repo.get_by_id(session, user_id)
                if not user:
                    raise UserNotFoundException(f"User {user_id} not found")
                if user.role != UserRole.CITIZEN:
                    raise PermissionDeniedException("No-show can only be recorded for citizens")
                if user.is_blocked:
                    raise PermissionDeniedException("Cannot record no-show for an already blocked user")

                user = await self.repo.increment_no_show_count(session, user_id)
                if not user:
                    raise UserNotFoundException(f"User {user_id} not found")

                if user.no_show_count >= _NO_SHOW_BLOCK_THRESHOLD:
                    user = await self.repo.set_block_status(session, user_id, {"is_blocked": True})

                return RecordNoShowResponseDTO.model_validate(user)


# ------------------------------
# Factory Function
# ------------------------------
@lru_cache
def get_user_service() -> UserService:
    return UserService(repo=get_user_repository())