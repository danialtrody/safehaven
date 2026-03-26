from functools import lru_cache
from typing import Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.database import async_session_maker
from src.dto.pledge_dto import (
    ContributorPledgeStatusCountsDTO,
    CreatePledgeRequestDTO,
    ManagerShelterContributorDTO,
    ManagerShelterContributorsListResponseDTO,
    MyShelterPledgesListResponseDTO,
    PledgeResponseDTO,
    PledgesListResponseDTO,
)

from src.exceptions import (
    ShelterNotFoundException,
    NeedNotFoundException,
    UserNotFoundException,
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
from src.repositories.user_repository import UserRepository, get_user_repository
from src.models.user_model import User



class PledgeService:
    def __init__(
        self,
        repo: Optional[PledgeRepository] = None,
        need_repo: Optional[NeedRepository] = None,
        shelter_repo: Optional[ShelterRepository] = None,
        shelter_block_repo: Optional[ShelterBlockRepository] = None,
        user_repo: Optional[UserRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ) -> None:
        self.repo = repo or PledgeRepository()
        self.need_repo = need_repo or NeedRepository()
        self.shelter_repo = shelter_repo or ShelterRepository()
        self.shelter_block_repo = shelter_block_repo or ShelterBlockRepository()
        self.user_repo = user_repo or UserRepository()
        self.session_maker = session_maker or async_session_maker

    async def _get_shelter_or_raise(
        self,
        session: AsyncSession,
        shelter_id: UUID,
    ) -> Shelter:
        shelter = await self.shelter_repo.get_by_id(session, shelter_id)
        if shelter is None:
            raise ShelterNotFoundException()
        return shelter

    async def _get_citizen_or_raise(
        self,
        session: AsyncSession,
        citizen_id: UUID,
    ) -> User:
        citizen = await self.user_repo.get_by_id(session, citizen_id)
        if citizen is None:
            raise UserNotFoundException()
        return citizen

    async def _get_need_in_shelter_or_raise(
        self,
        session: AsyncSession,
        shelter_id: UUID,
        need_id: UUID,
    ) -> Need:
        need = await self.need_repo.get_by_id_for_update(session, need_id)
        if need is None or need.shelter_id != str(shelter_id):
            raise NeedNotFoundException()
        return need

    async def _validate_and_get_remaining(
        self, session: AsyncSession, shelter_id: UUID, need_id: UUID
    ) -> tuple[Need, int]:
        need = await self._get_need_in_shelter_or_raise(session, shelter_id, need_id)
        remaining = need.quantity_needed - need.current_quantity - need.quantity_pledged
        if remaining <= 0:
            raise NeedFullyPledgedException()
        return need, remaining

    async def _create_pledge(
        self,
        session: AsyncSession,
        need: Need,
        citizen: User,
        quantity: int,
        deadline,
        status: PledgeStatus,
    ) -> Pledge:
        pledge = Pledge(
            citizen=citizen,
            need=need,
            shelter_id=need.shelter_id,
            quantity=quantity,
            deadline=deadline,
            status=status,
        )
        return await self.repo.create(session, pledge)

    async def _handle_exact_pledge(
        self, session: AsyncSession, need: Need, citizen: User, data: CreatePledgeRequestDTO
    ) -> list[Pledge]:
        created = await self._create_pledge(
            session=session,
            need=need,
            citizen=citizen,
            quantity=data.quantity,
            deadline=data.deadline,
            status=PledgeStatus.ACTIVE,
        )
        await self.need_repo.update(
            session, need.id, {"quantity_pledged": Need.quantity_pledged + data.quantity}
        )
        return [created]

    async def _handle_overflow_pledge(
        self, session: AsyncSession, need: Need, citizen: User, data: CreatePledgeRequestDTO, remaining: int
    ) -> list[Pledge]:
        
        existing_pending = await self.repo.get_pending_pledge_for_need(session, need.id)
        if existing_pending is not None:
            raise PledgePendingAlreadyExistsException()

        overflow = data.quantity - remaining

        created_active = await self._create_pledge(
            session=session,
            need=need,
            citizen=citizen,
            quantity=remaining,
            deadline=data.deadline,
            status=PledgeStatus.ACTIVE,
        )
        created_pending = await self._create_pledge(
            session=session,
            need=need,
            citizen=citizen,
            quantity=overflow,
            deadline=data.deadline,
            status=PledgeStatus.PENDING,
        )

        await self.need_repo.update(
            session, need.id, {"quantity_pledged": Need.quantity_pledged + remaining}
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
                await self._get_shelter_or_raise(session, shelter_id)
                citizen = await self._get_citizen_or_raise(session, citizen_id)

                if await self.shelter_block_repo.is_blocked(session, shelter_id, citizen_id):
                    raise CitizenBlockedAtShelterException()

                need, remaining = await self._validate_and_get_remaining(session, shelter_id, need_id)

                if data.quantity <= remaining:
                    pledges = await self._handle_exact_pledge(session, need, citizen, data)
                else:
                    pledges = await self._handle_overflow_pledge(session, need, citizen, data, remaining)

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
            await self._get_shelter_or_raise(session, shelter_id)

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
            shelter = await self._get_shelter_or_raise(session, shelter_id)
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

    async def get_my_shelter_contributors(
        self,
        manager_id: UUID,
    ) -> ManagerShelterContributorsListResponseDTO:
        async with self.session_maker() as session:
            shelter = await self.shelter_repo.get_by_manager_id(session, str(manager_id))
            if shelter is None:
                raise ShelterNotFoundException()

            status_rows = await self.repo.get_status_counts_by_shelter_id(session, shelter.id)
            if not status_rows:
                return ManagerShelterContributorsListResponseDTO(contributors=[])

            contributors_map: dict[str, dict] = {}
            for citizen_id, full_name, phone_number, pledge_status, count in status_rows:
                contributor_entry = contributors_map.setdefault(
                    citizen_id,
                    {
                        "full_name": full_name,
                        "phone_number": phone_number,
                        "status_counts": {},
                    },
                )
                contributor_entry["status_counts"][pledge_status] = count

            contributors: list[ManagerShelterContributorDTO] = []
            for user_id, contributor_data in contributors_map.items():
                user_status_counts = contributor_data["status_counts"]
                contributors.append(
                    ManagerShelterContributorDTO(
                        id=UUID(user_id),
                        full_name=contributor_data["full_name"],
                        phone_number=contributor_data["phone_number"],
                        pledge_counts=ContributorPledgeStatusCountsDTO(
                            active=user_status_counts.get(PledgeStatus.ACTIVE, 0),
                            cancelled=user_status_counts.get(PledgeStatus.CANCELLED, 0),
                            fulfilled=user_status_counts.get(PledgeStatus.FULFILLED, 0),
                            pending=user_status_counts.get(PledgeStatus.PENDING, 0),
                            declined=user_status_counts.get(PledgeStatus.DECLINED, 0),
                            expired=user_status_counts.get(PledgeStatus.EXPIRED, 0),
                        ),
                    )
                )

            contributors.sort(key=lambda c: c.full_name.lower())
            return ManagerShelterContributorsListResponseDTO(contributors=contributors)


@lru_cache
def get_pledge_service() -> PledgeService:
    return PledgeService(
        repo=get_pledge_repository(),
        need_repo=get_need_repository(),
        shelter_repo=get_shelter_repository(),
        shelter_block_repo=get_shelter_block_repository(),
        user_repo=get_user_repository(),
    )
