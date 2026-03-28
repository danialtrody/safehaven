from datetime import date, timedelta
from functools import lru_cache
from typing import Callable, Optional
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
    PledgeStatusResponseDTO,
)

from src.exceptions import (
    ShelterNotFoundException,
    NeedNotFoundException,
    UserNotFoundException,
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
from src.repositories.user_repository import UserRepository, get_user_repository
from src.models.user_model import User
from src.services.notification_service import NotificationService, get_notification_service
from src.services import notification_messages as msgs


class PledgeService:
    def __init__(
        self,
        repo: Optional[PledgeRepository] = None,
        need_repo: Optional[NeedRepository] = None,
        shelter_repo: Optional[ShelterRepository] = None,
        shelter_block_repo: Optional[ShelterBlockRepository] = None,
        user_repo: Optional[UserRepository] = None,
        notification_service: Optional[NotificationService] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
    ) -> None:
        self.repo = repo or PledgeRepository()
        self.need_repo = need_repo or NeedRepository()
        self.shelter_repo = shelter_repo or ShelterRepository()
        self.shelter_block_repo = shelter_block_repo or ShelterBlockRepository()
        self.user_repo = user_repo or UserRepository()
        self.notification_service = notification_service or NotificationService()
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
        manager_notification: tuple[str, str] | None = None
        citizen_notification: tuple[str, str] | None = None

        async with self.session_maker() as session:
            async with session.begin():
                shelter = await self._get_shelter_or_raise(session, shelter_id)
                citizen = await self._get_citizen_or_raise(session, citizen_id)

                if await self.shelter_block_repo.is_blocked(session, shelter_id, citizen_id):
                    raise CitizenBlockedAtShelterException()

                need, remaining = await self._validate_and_get_remaining(session, shelter_id, need_id)

                if data.quantity <= remaining:
                    pledges = await self._handle_exact_pledge(session, need, citizen, data)
                else:
                    pledges = await self._handle_overflow_pledge(session, need, citizen, data, remaining)

                manager = await self.user_repo.get_by_id(session, UUID(shelter.manager_id))
                if manager is not None:
                    manager_notification = (
                        manager.phone_number,
                        msgs.pledge_created_manager(citizen.full_name, need.title, shelter.name, data.quantity),
                    )

                citizen_notification = (
                    citizen.phone_number,
                    msgs.pledge_created_citizen(need.title, shelter.name, data.quantity),
                )

                response = PledgesListResponseDTO(
                    pledges=[PledgeResponseDTO.model_validate(p) for p in pledges]
                )

        if citizen_notification:
            await self.notification_service.send_whatsapp_message(*citizen_notification)
        if manager_notification:
            await self.notification_service.send_whatsapp_message(*manager_notification)

        return response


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
            for citizen_id, full_name, phone_number, is_blocked, pledge_status, count in status_rows:
                contributor_entry = contributors_map.setdefault(
                    citizen_id,
                    {
                        "full_name": full_name,
                        "phone_number": phone_number,
                        "is_blocked": is_blocked,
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
                        is_blocked=contributor_data["is_blocked"],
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

    _QUANTITY_SYNC: dict[tuple[PledgeStatus, PledgeStatus], Callable[[int], dict]] = {
        (PledgeStatus.ACTIVE, PledgeStatus.CANCELLED): lambda q: {"quantity_pledged": Need.quantity_pledged - q},
        (PledgeStatus.ACTIVE, PledgeStatus.EXPIRED):   lambda q: {"quantity_pledged": Need.quantity_pledged - q},
        (PledgeStatus.ACTIVE, PledgeStatus.FULFILLED): lambda q: {"quantity_pledged": Need.quantity_pledged - q,
                                                                  "current_quantity": Need.current_quantity + q},
        (PledgeStatus.PENDING, PledgeStatus.ACTIVE):   lambda q: {"quantity_pledged": Need.quantity_pledged + q},
    }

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
        """Adjust quantity_pledged / current_quantity on the Need after a status transition.
        PENDING pledges are not counted in quantity_pledged, so transitions from PENDING to
        CANCELLED/DECLINED/EXPIRED require no quantity adjustment."""
        
        action = self._QUANTITY_SYNC.get((old_status, new_status))
        if action is None:
            return
        need_id = UUID(pledge.need_id)
        await self.need_repo.update(session, need_id, action(pledge.quantity))

    async def update_pledge_status(
        self,
        shelter_id: UUID,
        need_id: UUID,
        pledge_id: UUID,
        new_status: PledgeStatus,
        current_user_id: UUID,
        current_user_role: UserRole,
    ) -> PledgeStatusResponseDTO:
        citizen_notification: tuple[str, str] | None = None
        manager_notification: tuple[str, str] | None = None

        async with self.session_maker() as session:
            async with session.begin():
                if current_user_role == UserRole.CITIZEN:
                    if await self.shelter_block_repo.is_blocked(session, shelter_id, current_user_id):
                        raise CitizenBlockedAtShelterException()

                shelter, need, pledge = await self._validate_pledge_belongs_to_need(
                    session, shelter_id, need_id, pledge_id
                )

                self._validate_transition(shelter, pledge, new_status, current_user_id, current_user_role)

                old_status = pledge.status
                await self.repo.set_status(session, pledge_id, new_status)
                await self._sync_need_quantities(session, pledge, old_status, new_status)

                citizen = await self.user_repo.get_by_id(session, UUID(pledge.citizen_id))
                manager = await self.user_repo.get_by_id(session, UUID(shelter.manager_id))

                if current_user_role == UserRole.MANAGER:
                    if citizen is not None:
                        msg = msgs.pledge_status_citizen(new_status, need.title, shelter.name, pledge.quantity)
                        if msg:
                            citizen_notification = (citizen.phone_number, msg)
                    if manager is not None and citizen is not None:
                        msg = msgs.pledge_status_manager(new_status, citizen.full_name, need.title, pledge.quantity)
                        if msg:
                            manager_notification = (manager.phone_number, msg)

                elif current_user_role == UserRole.CITIZEN:
                    if citizen is not None:
                        citizen_notification = (
                            citizen.phone_number,
                            msgs.pledge_cancelled_citizen(need.title, shelter.name, pledge.quantity),
                        )
                    if manager is not None and citizen is not None:
                        manager_notification = (
                            manager.phone_number,
                            msgs.pledge_cancelled_manager(citizen.full_name, need.title, shelter.name, pledge.quantity),
                        )

        if citizen_notification:
            await self.notification_service.send_whatsapp_message(*citizen_notification)
        if manager_notification:
            await self.notification_service.send_whatsapp_message(*manager_notification)

        return PledgeStatusResponseDTO(id=pledge_id, status=new_status)

    async def send_deadline_reminders(self, days_ahead: int = 2) -> int:
        """Sends WhatsApp reminders to citizens (and managers) whose ACTIVE or PENDING
        pledges are due in exactly `days_ahead` days. Returns the number of pledges reminded."""
        target_date = date.today() + timedelta(days=days_ahead)
        notifications: list[tuple[str, str]] = []

        async with self.session_maker() as session:
            async with session.begin():
                pledges = await self.repo.get_pledges_expiring_on(session, target_date)

                deadline_str = target_date.strftime("%Y-%m-%d")
                manager_cache: dict[str, object] = {}

                for pledge in pledges:
                    if not pledge.citizen or not pledge.need or not pledge.shelter:
                        continue

                    notifications.append((
                        pledge.citizen.phone_number,
                        msgs.pledge_reminder_citizen(
                            pledge.need.title,
                            pledge.shelter.name,
                            pledge.quantity,
                            deadline_str,
                        ),
                    ))

                    if pledge.shelter.manager_id not in manager_cache:
                        manager_cache[pledge.shelter.manager_id] = await self.user_repo.get_by_id(
                            session, UUID(pledge.shelter.manager_id)
                        )
                    manager = manager_cache[pledge.shelter.manager_id]
                    if manager:
                        notifications.append((
                            manager.phone_number,
                            msgs.pledge_reminder_manager(
                                pledge.citizen.full_name,
                                pledge.need.title,
                                pledge.shelter.name,
                                pledge.quantity,
                                deadline_str,
                            ),
                        ))

        for phone, message in notifications:
            await self.notification_service.send_whatsapp_message(phone, message)

        return len(pledges)

    async def expire_overdue_pledges(self) -> int:
        """Marks overdue pledges as terminal:
        - ACTIVE → EXPIRED
        - PENDING → DECLINED (manager never acted; no quantity adjustment needed)
        Returns the number of pledges processed."""
        notifications: list[tuple[str, str]] = []

        async with self.session_maker() as session:
            async with session.begin():
                rows = await self.repo.get_active_expired_pledges(session)
                shelter_cache: dict[str, object] = {}
                manager_cache: dict[str, object] = {}

                for pledge, shelter_id_str in rows:
                    old_status = pledge.status
                    new_status = PledgeStatus.DECLINED if old_status == PledgeStatus.PENDING else PledgeStatus.EXPIRED

                    await self.repo.set_status(session, UUID(pledge.id), new_status)
                    await self._sync_need_quantities(session, pledge, old_status, new_status)

                    if pledge.citizen and pledge.need:
                        citizen_msg = msgs.pledge_expired_citizen(new_status, pledge.need.title, pledge.quantity)
                        notifications.append((pledge.citizen.phone_number, citizen_msg))

                        if shelter_id_str not in shelter_cache:
                            shelter_cache[shelter_id_str] = await self.shelter_repo.get_by_id(session, UUID(shelter_id_str))
                        shelter = shelter_cache[shelter_id_str]
                        if shelter:
                            if shelter.manager_id not in manager_cache:
                                manager_cache[shelter.manager_id] = await self.user_repo.get_by_id(session, UUID(shelter.manager_id))
                            manager = manager_cache[shelter.manager_id]
                            if manager:
                                manager_msg = msgs.pledge_expired_manager(new_status, pledge.citizen.full_name, pledge.need.title, shelter.name, pledge.quantity)
                                notifications.append((manager.phone_number, manager_msg))

        for phone, message in notifications:
            await self.notification_service.send_whatsapp_message(phone, message)

        return len(rows)


@lru_cache
def get_pledge_service() -> PledgeService:
    return PledgeService(
        repo=get_pledge_repository(),
        need_repo=get_need_repository(),
        shelter_repo=get_shelter_repository(),
        shelter_block_repo=get_shelter_block_repository(),
        user_repo=get_user_repository(),
        notification_service=get_notification_service(),
    )
