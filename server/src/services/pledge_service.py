from functools import lru_cache
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.database import async_session_maker
from src.dto.pledge_dto import (
    CreatePledgeRequestDTO,
    MyShelterPledgesListResponseDTO,
    PledgeResponseDTO,
    PledgesListResponseDTO,
)

from src.exceptions import (
    ShelterNotFoundException,
    NeedNotFoundException,
    NeedFullyPledgedException,
    PledgePendingAlreadyExistsException,
    PermissionDeniedException,
    CitizenBlockedAtShelterException,

)
from src.models.need_model import Need
from src.models.pledge_model import Pledge, PledgeStatus
from src.models.shelter_model import Shelter
from src.repositories.need_repository import NeedRepository, get_need_repository
from src.repositories.pledge_repository import PledgeRepository, get_pledge_repository
from src.repositories.shelter_repository import ShelterRepository, get_shelter_repository
from src.repositories.shelter_block_repository import ShelterBlockRepository, get_shelter_block_repository



class PledgeService:
    def __init__(
        self,
        repo: Optional[PledgeRepository] = None,
        need_repo: Optional[NeedRepository] = None,
        shelter_repo: Optional[ShelterRepository] = None,
        shelter_block_repo: Optional[ShelterBlockRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ) -> None:
        self.repo = repo or PledgeRepository()
        self.need_repo = need_repo or NeedRepository()
        self.shelter_repo = shelter_repo or ShelterRepository()
        self.shelter_block_repo = shelter_block_repo or ShelterBlockRepository()
        self.session_maker = session_maker or async_session_maker

    async def _get_need(self, session: AsyncSession, shelter_id: UUID, need_id: UUID) -> tuple[Shelter, Need]:
        shelter = await self.shelter_repo.get_by_id(session, shelter_id)
        if shelter is None:
            raise ShelterNotFoundException()
        need = await self.need_repo.get_by_id_for_update(session, need_id)
        if need is None or need.shelter_id != str(shelter_id):
            raise NeedNotFoundException()
        return shelter, need

    async def _validate_and_get_remaining(
        self, session: AsyncSession, shelter_id: UUID, need_id: UUID
    ) -> tuple[Need, int]:
        _, need = await self._get_need(session, shelter_id, need_id)
        remaining = need.quantity_needed - need.current_quantity - need.quantity_pledged
        if remaining <= 0:
            raise NeedFullyPledgedException()
        return need, remaining

    async def _handle_exact_pledge(
        self, session: AsyncSession, need_id: UUID, citizen_id: UUID, data: CreatePledgeRequestDTO
    ) -> list[Pledge]:
        pledge = Pledge(
            citizen_id=str(citizen_id),
            need_id=str(need_id),
            quantity=data.quantity,
            deadline=data.deadline,
            status=PledgeStatus.ACTIVE,
        )
        created = await self.repo.create(session, pledge)
        await self.need_repo.update(
            session, need_id, {"quantity_pledged": Need.quantity_pledged + data.quantity}
        )
        return [created]

    async def _handle_overflow_pledge(
        self, session: AsyncSession, need_id: UUID, citizen_id: UUID, data: CreatePledgeRequestDTO, remaining: int
    ) -> list[Pledge]:
        
        existing_pending = await self.repo.get_pending_pledge_for_need(session, need_id)
        if existing_pending is not None:
            raise PledgePendingAlreadyExistsException()

        overflow = data.quantity - remaining

        active_pledge = Pledge(
            citizen_id=str(citizen_id),
            need_id=str(need_id),
            quantity=remaining,
            deadline=data.deadline,
            status=PledgeStatus.ACTIVE,
        )
        created_active = await self.repo.create(session, active_pledge)

        pending_pledge = Pledge(
            citizen_id=str(citizen_id),
            need_id=str(need_id),
            quantity=overflow,
            deadline=data.deadline,
            status=PledgeStatus.PENDING,
        )
        created_pending = await self.repo.create(session, pending_pledge)

        await self.need_repo.update(
            session, need_id, {"quantity_pledged": Need.quantity_pledged + remaining}
        )
        return [created_active, created_pending]

    async def create_pledge(
        self,
        shelter_id: UUID,
        need_id: UUID,
        citizen_id: UUID,
        data: CreatePledgeRequestDTO,
    ) -> PledgesListResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                if await self.shelter_block_repo.is_blocked(session, shelter_id, citizen_id):
                    raise CitizenBlockedAtShelterException()

                _, remaining = await self._validate_and_get_remaining(session, shelter_id, need_id)

                if data.quantity <= remaining:
                    pledges = await self._handle_exact_pledge(session, need_id, citizen_id, data)
                else:
                    pledges = await self._handle_overflow_pledge(session, need_id, citizen_id, data, remaining)

                return PledgesListResponseDTO(
                    pledges=[PledgeResponseDTO.model_validate(p) for p in pledges]
                )


    async def get_my_pledges_for_shelter(
        self,
        shelter_id: UUID,
        citizen_id: UUID,
        page: int = 1,
        limit: int = 20,
        status: Optional[PledgeStatus] = None,
    ) -> MyShelterPledgesListResponseDTO:
        async with self.session_maker() as session:
            shelter = await self.shelter_repo.get_by_id(session, shelter_id)
            if shelter is None:
                raise ShelterNotFoundException()

            pledges, total = await self.repo.get_citizen_pledges_for_shelter(
                session,
                shelter_id,
                citizen_id,
                status=status,
                page=page,
                limit=limit,
            )
            return MyShelterPledgesListResponseDTO(
                pledges=[PledgeResponseDTO.model_validate(p) for p in pledges],
                page=page,
                limit=limit,
                total=total,
            )

    async def get_shelter_pledges_for_management(
        self,
        shelter_id: UUID,
        manager_id: UUID,
        page: int = 1,
        limit: int = 20,
        status: Optional[PledgeStatus] = None,
    ) -> MyShelterPledgesListResponseDTO:
        async with self.session_maker() as session:
            shelter = await self.shelter_repo.get_by_id(session, shelter_id)
            if shelter is None:
                raise ShelterNotFoundException(f"Shelter with id {shelter_id} not found.")
            if shelter.manager_id != str(manager_id):
                raise PermissionDeniedException(
                    "You can only view pledges for shelters you manage."
                )

            pledges, total = await self.repo.get_all_pledges_for_shelter(
                session,
                shelter_id,
                status=status,
                page=page,
                limit=limit,
            )
            return MyShelterPledgesListResponseDTO(
                pledges=[PledgeResponseDTO.model_validate(p) for p in pledges],
                page=page,
                limit=limit,
                total=total,
            )


@lru_cache
def get_pledge_service() -> PledgeService:
    return PledgeService(
        repo=get_pledge_repository(),
        need_repo=get_need_repository(),
        shelter_repo=get_shelter_repository(),
        shelter_block_repo=get_shelter_block_repository(),

    )
