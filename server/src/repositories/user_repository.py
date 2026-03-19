from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from .base_repository import BaseRepository
from src.models.user_model import User
import uuid
from functools import lru_cache


class UserRepository(BaseRepository[User]):
    def __init__(self):
        super().__init__(User)

    async def get_by_phone_number(self, session: AsyncSession, phone_number: str) -> User | None:
        result = await session.execute(select(User).where(User.phone_number == phone_number))
        return result.scalar_one_or_none()

    async def increment_no_show_count(self, session: AsyncSession, user_id: uuid.UUID) -> User | None:
        await session.execute(
            update(User)
            .where(User.id == str(user_id))
            .values(no_show_count=User.no_show_count + 1)
        )
        await session.flush()
        return await self.get_by_id(session, user_id)

    async def update_profile(self, session: AsyncSession, user_id: uuid.UUID, update_data: dict) -> User | None:
        return await self.update(session, user_id, update_data)

    async def set_block_status(self, session: AsyncSession, user_id: uuid.UUID, is_blocked: bool) -> User | None:
        return await self.update(session, user_id, {"is_blocked": is_blocked})


@lru_cache
def get_user_repository() -> UserRepository:
    return UserRepository()
