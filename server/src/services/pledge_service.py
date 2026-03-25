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
    PledgeStatusResponseDTO,
)

from src.exceptions import (
    ShelterNotFoundException,
    NeedNotFoundException,
    NeedFullyPledgedException,
    PledgeNotFoundException,
    PledgePendingAlreadyExistsException,
    PermissionDeniedException,
    CitizenBlockedAtShelterException,
    InvalidPledgeStatusTransitionException,
)
from src.models.need_model import Need
from src.models.pledge_model import Pledge, PledgeStatus
from src.models.shelter_model import Shelter
from src.models.user_model import UserRole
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

    async def _fetch_shelter_need(self, session: AsyncSession, shelter_id: UUID, need_id: UUID) -> tuple[Shelter, Need]:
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
        _, need = await self._fetch_shelter_need(session, shelter_id, need_id)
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


    
    _MANAGER_TRANSITIONS: dict[PledgeStatus, set[PledgeStatus]] = {
        PledgeStatus.PENDING: {PledgeStatus.ACTIVE, PledgeStatus.DECLINED},
        PledgeStatus.ACTIVE: {PledgeStatus.FULFILLED},
    }
    _CITIZEN_TRANSITIONS: dict[PledgeStatus, set[PledgeStatus]] = {
        PledgeStatus.ACTIVE: {PledgeStatus.CANCELLED},
        PledgeStatus.PENDING: {PledgeStatus.CANCELLED},
    }

    async def _validate_pledge_belongs_to_need(
        self, session: AsyncSession, shelter_id: UUID, need_id: UUID, pledge_id: UUID
    ) -> tuple[Shelter, Need, Pledge]:
        shelter = await self.shelter_repo.get_by_id(session, shelter_id)
        if shelter is None:
            raise ShelterNotFoundException()

        need = await self.need_repo.get_by_id_for_update(session, need_id)
        if need is None or need.shelter_id != str(shelter_id):
            raise NeedNotFoundException()

        pledge = await self.repo.get_pledge_for_need(session, pledge_id, need_id)
        if pledge is None:
            raise PledgeNotFoundException()

        return shelter, need, pledge

    def _validate_transition(
        self,
        shelter: Shelter,
        pledge: Pledge,
        new_status: PledgeStatus,
        current_user_id: UUID,
        current_user_role: UserRole,
    ) -> None:
        current_status = pledge.status

        if current_user_role == UserRole.MANAGER:
            if shelter.manager_id != str(current_user_id):
                raise PermissionDeniedException("You do not manage this shelter.")
            allowed = self._MANAGER_TRANSITIONS.get(current_status, set())
        elif current_user_role == UserRole.CITIZEN:
            if pledge.citizen_id != str(current_user_id):
                raise PermissionDeniedException("You do not own this pledge.")
            allowed = self._CITIZEN_TRANSITIONS.get(current_status, set())
        else:
            raise PermissionDeniedException("Unknown role.")

        if new_status not in allowed:
            raise InvalidPledgeStatusTransitionException(
                f"Cannot transition from {current_status.value} to {new_status.value}."
            )

    async def _sync_need_quantities(
        self,
        session: AsyncSession,
        pledge: Pledge,
        old_status: PledgeStatus,
        new_status: PledgeStatus,
    ) -> None:
        """Adjust quantity_pledged / current_quantity on the Need after a status transition."""
        need_id = UUID(pledge.need_id)

        if old_status == PledgeStatus.ACTIVE:
            if new_status in (PledgeStatus.CANCELLED, PledgeStatus.EXPIRED):
                await self.need_repo.update(
                    session, need_id, {"quantity_pledged": Need.quantity_pledged - pledge.quantity}
                )
            elif new_status == PledgeStatus.FULFILLED:
                await self.need_repo.update(
                    session,
                    need_id,
                    {
                        "quantity_pledged": Need.quantity_pledged - pledge.quantity,
                        "current_quantity": Need.current_quantity + pledge.quantity,
                    },
                )
        elif old_status == PledgeStatus.PENDING and new_status == PledgeStatus.ACTIVE:
            await self.need_repo.update(
                session, need_id, {"quantity_pledged": Need.quantity_pledged + pledge.quantity}
            )

    async def update_pledge_status(
        self,
        shelter_id: UUID,
        need_id: UUID,
        pledge_id: UUID,
        new_status: PledgeStatus,
        current_user_id: UUID,
        current_user_role: UserRole,
    ) -> PledgeStatusResponseDTO:
        async with self.session_maker() as session:
            async with session.begin():
                if current_user_role == UserRole.CITIZEN:
                    if await self.shelter_block_repo.is_blocked(session, shelter_id, current_user_id):
                        raise CitizenBlockedAtShelterException()

                shelter, _, pledge = await self._validate_pledge_belongs_to_need(
                    session, shelter_id, need_id, pledge_id
                )

                self._validate_transition(shelter, pledge, new_status, current_user_id, current_user_role)

                old_status = pledge.status
                await self.repo.set_status(session, pledge_id, new_status)
                await self._sync_need_quantities(session, pledge, old_status, new_status)

                return PledgeStatusResponseDTO(id=pledge_id, status=new_status)

    async def expire_overdue_pledges(self) -> int:
        """Marks all ACTIVE/PENDING pledges past their deadline as EXPIRED.
        Increments no_show only for previously ACTIVE pledges.
        Returns the number of pledges expired."""
        async with self.session_maker() as session:
            async with session.begin():
                rows = await self.repo.get_active_expired_pledges(session)
                for pledge, shelter_id_str in rows:
                    old_status = pledge.status
                    await self.repo.set_status(session, UUID(pledge.id), PledgeStatus.EXPIRED)
                    await self._sync_need_quantities(session, pledge, old_status, PledgeStatus.EXPIRED)
                    if old_status == PledgeStatus.ACTIVE:
                        await self.shelter_block_repo.increment_no_show(
                            session, UUID(shelter_id_str), UUID(pledge.citizen_id)
                        )
                return len(rows)


@lru_cache
def get_pledge_service() -> PledgeService:
    return PledgeService(
        repo=get_pledge_repository(),
        need_repo=get_need_repository(),
        shelter_repo=get_shelter_repository(),
        shelter_block_repo=get_shelter_block_repository(),

    )
