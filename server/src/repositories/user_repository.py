from functools import lru_cache
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .base_repository import BaseRepository
from src.models.user_model import User
import uuid


class UserRepository(BaseRepository[User]):
    def __init__(self):
        super().__init__(User)

    async def get_by_phone_number(self, session: AsyncSession, phone_number: str) -> User | None:
        result = await session.execute(select(User).where(User.phone_number == phone_number))
        return result.scalar_one_or_none()

    async def update_profile(self, session: AsyncSession, user_id: uuid.UUID, update_data: dict) -> User | None:
        return await self.update(session, user_id, update_data)

    async def get_by_ids(self, session: AsyncSession, user_ids: list[str]) -> list[User]:
        if not user_ids:
            return []
        result = await session.execute(select(User).where(User.id.in_(user_ids)))
        return list(result.scalars().all())


@lru_cache
def get_user_repository() -> UserRepository:
    return UserRepository()
