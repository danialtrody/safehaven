from functools import lru_cache
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.database import async_session_maker
from src.dto.pledge_dto import CreatePledgeRequestDTO, PledgeResponseDTO
from src.exceptions import ShelterNotFoundException, NeedNotFoundException
from src.models.need_model import Need
from src.models.pledge_model import Pledge, PledgeStatus
from src.repositories.need_repository import NeedRepository, get_need_repository
from src.repositories.pledge_repository import PledgeRepository, get_pledge_repository
from src.repositories.shelter_repository import ShelterRepository, get_shelter_repository


class PledgeService:
    def __init__(
        self,
        repo: Optional[PledgeRepository] = None,
        need_repo: Optional[NeedRepository] = None,
        shelter_repo: Optional[ShelterRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ):
        self.repo = repo or PledgeRepository()
        self.need_repo = need_repo or NeedRepository()
        self.shelter_repo = shelter_repo or ShelterRepository()
        self.session_maker = session_maker or async_session_maker

    async def create_pledge(
        self,
        shelter_id: UUID,
        need_id: UUID,
        citizen_id: UUID,
        data: CreatePledgeRequestDTO,
    ) -> PledgeResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                shelter = await self.shelter_repo.get_by_id(session, shelter_id)
                if shelter is None:
                    raise ShelterNotFoundException("Shelter not found.")

                need = await self.need_repo.get_by_id(session, need_id)
                if need is None or need.shelter_id != str(shelter_id):
                    raise NeedNotFoundException("Need not found.")

                pledge = Pledge(
                    citizen_id=str(citizen_id),
                    need_id=str(need_id),
                    quantity=data.quantity,
                    deadline=data.deadline,
                    status=PledgeStatus.ACTIVE,
                )
                created = await self.repo.create(session, pledge)

                await self.need_repo.update(
                    session,
                    need_id,
                    {"quantity_pledged": Need.quantity_pledged + data.quantity},
                )

                return PledgeResponseDTO.model_validate(created)


# ------------------------------
# Factory Function
# ------------------------------
@lru_cache
def get_pledge_service() -> PledgeService:
    return PledgeService(
        repo=get_pledge_repository(),
        need_repo=get_need_repository(),
        shelter_repo=get_shelter_repository(),
    )