from typing import Optional
from functools import lru_cache
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.repositories.shelter_repository import ShelterRepository
from src.models.shelter_model import Shelter
from src.models.user_model import User
from src.dto.shelter_dto  import CreateShelterRequestDTO, ShelterResponseDTO, AddressDTO
from src.database import async_session_maker


def shelter_to_dict(shelter: Shelter) -> dict:
    return {
        "id": str(shelter.id),
        "name": shelter.name,
        "address": {
            "street": shelter.street,
            "city": shelter.city,
            "zip_code": shelter.zip_code,
        },
        "latitude": shelter.latitude,
        "longitude": shelter.longitude,
        "max_capacity": shelter.max_capacity,
        "status": shelter.status,
        "is_wheelchair_accessible": shelter.is_wheelchair_accessible,
        "contact_phone": shelter.contact_phone,
        "pet_friendly": shelter.pet_friendly,
        "opening_hours": shelter.opening_hours,
    }


class ShelterService:
    def __init__(
        self,
        repo: Optional[ShelterRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ):
        self.repo = repo or ShelterRepository()
        self.session_maker = session_maker or async_session_maker

    async def create_shelter(self, data: CreateShelterRequestDTO, manager: User) -> ShelterResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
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
                    manager_id=str(manager.id),
                )
                created = await self.repo.create(session, shelter)
                return ShelterResponseDTO.model_validate(shelter_to_dict(created))



# ------------------------------
# Factory Function
# ------------------------------
@lru_cache
def get_shelter_repository() -> ShelterRepository:
    return ShelterRepository()


@lru_cache
def get_shelter_service() -> ShelterService:
    return ShelterService(repo=get_shelter_repository())