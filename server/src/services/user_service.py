from typing import Optional
import uuid
from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from passlib.context import CryptContext
from sqlalchemy.exc import IntegrityError

from src.repositories.user_repository import UserRepository
from src.dto.user_dto import (
    UpdateProfileRequestDTO,
    UpdateProfileResponseDTO,
    BlockUserRequestDTO,
    BlockUserResponseDTO,
)
from src.models.user_model import User
from src.database import async_session_maker
from src.exceptions import UserNotFoundException, UserAlreadyExistsException


def user_to_dict(user: User) -> dict:
    return {
        "id": str(user.id),
        "user_id": str(user.id),
        "full_name": user.full_name,
        "phone_number": user.phone_number,
        "role": getattr(user.role, "value", None),
        "no_show_count": user.no_show_count,
        "is_blocked": user.is_blocked,
    }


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
                    raise UserAlreadyExistsException("Phone number already exists")
                if not user:
                    raise UserNotFoundException("User not found")
                return UpdateProfileResponseDTO.model_validate(user_to_dict(user))

    async def set_block_status(
        self, user_id: uuid.UUID, data: BlockUserRequestDTO
    ) -> BlockUserResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                user = await self.repo.set_block_status(
                    session, user_id, data.is_blocked
                )
                if not user:
                    raise UserNotFoundException("User not found")
                return BlockUserResponseDTO.model_validate(user_to_dict(user))


# ------------------------------
# Factory Function
# ------------------------------
@lru_cache
def get_user_repository() -> UserRepository:
    return UserRepository()


@lru_cache
def get_user_service() -> UserService:
    return UserService(repo=get_user_repository())
