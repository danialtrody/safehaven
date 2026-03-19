from typing import Optional
from uuid import UUID
from functools import lru_cache
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.repositories.shelter_repository import ShelterRepository, get_shelter_repository
from src.repositories.user_repository import UserRepository, get_user_repository
from src.models.shelter_model import Shelter
from src.models.user_model import UserRole
from src.dto.shelter_dto  import CreateShelterRequestDTO, ShelterResponseDTO
from src.database import async_session_maker
from src.mappers.shelter_mapper import shelter_to_dict
from src.exceptions import PermissionDeniedException


class ShelterService:
    def __init__(
        self,
        repo: Optional[ShelterRepository] = None,
        user_repo: Optional[UserRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ):
        self.repo = repo or ShelterRepository()
        self.user_repo = user_repo or UserRepository()
        self.session_maker = session_maker or async_session_maker

    async def create_shelter(self, data: CreateShelterRequestDTO, manager_id: UUID) -> ShelterResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                user = await self.user_repo.get_by_id(session, manager_id)
                if user is None or user.role != UserRole.MANAGER:
                    raise PermissionDeniedException("Only managers can create shelters.")
                shelter = Shelter(
                    name=data.name,
                    street=data.address.street,
                    city=data.address.city,
                    zip_code=data.address.zip_code,
                    latitude=data.latitude,
                    longitude=data.longitude,
                    max_capacity=data.max_capacity,
                    status=data.status,
                    is_wheelchair_accessible=data.is_wheelchair_accessible,
                    contact_phone=data.contact_phone,
                    pet_friendly=data.pet_friendly,
                    opening_hours=data.opening_hours,
                    manager_id=str(manager_id),
                )
                created = await self.repo.create(session, shelter)
                return ShelterResponseDTO.model_validate(shelter_to_dict(created))



# ------------------------------
# Factory Function
# ------------------------------
@lru_cache
def get_shelter_service() -> ShelterService:
    return ShelterService(repo=get_shelter_repository(), user_repo=get_user_repository())