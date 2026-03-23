from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, update, delete
from typing import Type, TypeVar, Generic
import uuid


T = TypeVar("T")

 
# ------------------------------
# Base Repository
# ------------------------------
class BaseRepository(Generic[T]):
    """Provides generic CRUD operations for any SQLAlchemy model."""
    def __init__(self, model: Type[T]):
        self.model = model

    async def get_by_id(self, session: AsyncSession, id: uuid.UUID) -> T | None:
        result = await session.execute(select(self.model).where(self.model.id == str(id)))
        return result.scalar_one_or_none()

    async def get_all(self, session: AsyncSession) -> list[T]:
        result = await session.execute(select(self.model))
        return result.scalars().all()

    async def count(self, session: AsyncSession, *whereclause) -> int:
        """Count rows for this model, optionally filtered by WHERE clause(s)."""
        stmt = select(func.count()).select_from(self.model)
        if whereclause:
            stmt = stmt.where(*whereclause)
        result = await session.execute(stmt)
        return int(result.scalar_one())

    async def create(self, session: AsyncSession, obj: T) -> T:
        session.add(obj)
        await session.flush()
        await session.refresh(obj)
        return obj

    async def update(self, session: AsyncSession, id: uuid.UUID, update_data: dict) -> T | None:
        await session.execute(
            update(self.model).where(self.model.id == str(id)).values(**update_data)
        )
        await session.flush()
        return await self.get_by_id(session, id)

    async def delete(self, session: AsyncSession, id: uuid.UUID) -> bool:
        result = await session.execute(
            delete(self.model).where(self.model.id == str(id))
        )
        await session.flush()
        return result.rowcount > 0