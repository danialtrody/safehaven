from functools import lru_cache
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.repositories.shelter_repository import ShelterRepository, get_shelter_repository
from src.models.shelter_model import Shelter, ShelterStatus
from src.dto.shelter_dto import (
    CreateShelterRequestDTO,
    UpdateShelterRequestDTO,
    ShelterResponseDTO,
    SheltersListResponseDTO,
    PledgedShelterResponseDTO,
    PledgedSheltersListResponseDTO,
)
from src.database import async_session_maker
from src.exceptions import PermissionDeniedException, ShelterNotFoundException


class ShelterService:
    def __init__(
        self,
        repo: Optional[ShelterRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ):
        self.repo = repo or ShelterRepository()
        self.session_maker = session_maker or async_session_maker

    async def create_shelter(self, data: CreateShelterRequestDTO, manager_id: UUID) -> ShelterResponseDTO:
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
                    manager_id=str(manager_id),
                )
                created = await self.repo.create(session, shelter)

                return ShelterResponseDTO.model_validate(created)

    async def get_shelters(
        self,
        city: Optional[str] = None,
        status: Optional[ShelterStatus] = None,
        wheelchair: Optional[bool] = None,
        page: int = 1,
        limit: int = 20,
    ) -> SheltersListResponseDTO:
        async with self.session_maker() as session:
            shelters, total = await self.repo.get_all_shelters(
                session, city=city, status=status, wheelchair=wheelchair, page=page, limit=limit
            )
            return SheltersListResponseDTO(
                shelters=[ShelterResponseDTO.model_validate(shelter) for shelter in shelters],
                page=page,
                limit=limit,
                total=total,
            )

    async def get_shelters_where_citizen_has_pledges(
        self,
        citizen_id: UUID,
        page: int = 1,
        limit: int = 20,
    ) -> PledgedSheltersListResponseDTO:
        async with self.session_maker() as session:
            shelter_rows, total = await self.repo.get_shelters_where_citizen_has_pledges(
                session,
                citizen_id,
                page=page,
                limit=limit,
            )
            return PledgedSheltersListResponseDTO(
                shelters=[
                    PledgedShelterResponseDTO.model_validate(
                        {
                            **ShelterResponseDTO.model_validate(shelter).model_dump(),
                            "is_blocked": is_blocked,
                        }
                    )
                    for shelter, is_blocked in shelter_rows
                ],
                page=page,
                limit=limit,
                total=total,
            )

    async def update_shelter(self, shelter_id: UUID, data: UpdateShelterRequestDTO, manager_id: UUID) -> ShelterResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                shelter = await self.repo.get_by_id(session, shelter_id)
                if shelter is None:
                    raise ShelterNotFoundException()

                if shelter.manager_id != str(manager_id):
                    raise PermissionDeniedException("You can only update shelters you manage.")

                payload = data.model_dump(exclude_unset=True)
                if "address" in payload and data.address:
                    payload["address"] = data.address.model_dump(exclude_unset=True)
                    update_data = {**payload.pop("address"), **payload}
                else:
                    update_data = payload

                if not update_data:
                    return ShelterResponseDTO.model_validate(shelter)

                updated = await self.repo.update(session, shelter_id, update_data)
                return ShelterResponseDTO.model_validate(updated)

    async def get_shelter_by_id(self, shelter_id: UUID) -> ShelterResponseDTO:
        async with self.session_maker() as session:
            shelter = await self.repo.get_by_id(session, shelter_id)
            if shelter is None:
                raise ShelterNotFoundException()
            return ShelterResponseDTO.model_validate(shelter)


# ------------------------------
# Factory Function
# ------------------------------
@lru_cache
def get_shelter_service() -> ShelterService:
    return ShelterService(repo=get_shelter_repository())
