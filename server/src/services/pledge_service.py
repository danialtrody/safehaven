from functools import lru_cache
from typing import Any, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.database import async_session_maker
from src.dto.pledge_dto import CreatePledgeRequestDTO, PledgeResponseDTO, ReviewOverflowRequestDTO
from src.exceptions import (
    ShelterNotFoundException,
    NeedNotFoundException,
    NeedFullyPledgedException,
    PledgeNotFoundException,
    PledgeOverflowAlreadyReviewedException,
    InvalidOverflowQuantityException,
    PermissionDeniedException,
)
from src.models.need_model import Need
from src.models.pledge_model import Pledge, PledgeStatus
from src.models.shelter_model import Shelter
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

    async def _get_need(self, session: AsyncSession, shelter_id: UUID, need_id: UUID) -> tuple[Shelter, Need]:
        shelter = await self.shelter_repo.get_by_id(session, shelter_id)
        if shelter is None:
            raise ShelterNotFoundException("Shelter not found.")
        need = await self.need_repo.get_by_id_for_update(session, need_id)
        if need is None or need.shelter_id != str(shelter_id):
            raise NeedNotFoundException("Need not found.")
        return shelter, need

    async def _get_pledge(self, session: AsyncSession, need_id: UUID, pledge_id: UUID) -> Pledge:
        pledge = await self.repo.get_by_id(session, pledge_id)
        if pledge is None or pledge.need_id != str(need_id):
            raise PledgeNotFoundException("Pledge not found.")
        return pledge

    async def create_pledge(
        self,
        shelter_id: UUID,
        need_id: UUID,
        citizen_id: UUID,
        data: CreatePledgeRequestDTO,
    ) -> PledgeResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                _, need = await self._get_need(session, shelter_id, need_id)

                remaining = need.quantity_needed - need.current_quantity - need.quantity_pledged
                if remaining <= 0:
                    raise NeedFullyPledgedException("This need has already been fully pledged.")

                approved = min(data.quantity, remaining)
                overflow = data.quantity - approved

                pledge = Pledge(
                    citizen_id=str(citizen_id),
                    need_id=str(need_id),
                    quantity=approved,
                    overflow_quantity=overflow,
                    deadline=data.deadline,
                    status=PledgeStatus.ACTIVE,
                )
                created = await self.repo.create(session, pledge)
                await self.need_repo.update(session, need_id, {"quantity_pledged": Need.quantity_pledged + approved})

                return PledgeResponseDTO.model_validate(created)

    async def review_overflow(
        self,
        shelter_id: UUID,
        need_id: UUID,
        pledge_id: UUID,
        manager_id: UUID,
        data: ReviewOverflowRequestDTO,
    ) -> PledgeResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                shelter, _ = await self._get_need(session, shelter_id, need_id)

                if shelter.manager_id != str(manager_id):
                    raise PermissionDeniedException("You do not own this shelter.")

                pledge = await self._get_pledge(session, need_id, pledge_id)

                if pledge.overflow_quantity == 0:
                    raise PledgeOverflowAlreadyReviewedException("No pending overflow on this pledge.")

                if data.accepted_quantity > pledge.overflow_quantity:
                    raise InvalidOverflowQuantityException(
                        f"accepted_quantity ({data.accepted_quantity}) exceeds overflow_quantity ({pledge.overflow_quantity})."
                    )

                updates: dict[str, Any] = {
                    "overflow_quantity": 0,
                    "quantity": Pledge.quantity + data.accepted_quantity,
                }
                if data.accepted_quantity > 0:
                    await self.need_repo.update(
                        session, need_id, {"quantity_pledged": Need.quantity_pledged + data.accepted_quantity}
                    )

                updated = await self.repo.update(session, pledge_id, updates)
                return PledgeResponseDTO.model_validate(updated)


@lru_cache
def get_pledge_service() -> PledgeService:
    return PledgeService(
        repo=get_pledge_repository(),
        need_repo=get_need_repository(),
        shelter_repo=get_shelter_repository(),
    )
