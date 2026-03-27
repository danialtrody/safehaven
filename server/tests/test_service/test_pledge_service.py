from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import ANY, AsyncMock, MagicMock
from uuid import uuid4

import pytest
from pydantic import ValidationError

from src.services.pledge_service import PledgeService

from src.dto.pledge_dto import (
    CreatePledgeRequestDTO,
    MyShelterPledgesListResponseDTO,
    PledgeResponseDTO,
    PledgesListResponseDTO,
    PledgeStatusResponseDTO,
)
from src.exceptions import (
    CitizenBlockedAtShelterException,
    InvalidPledgeStatusTransitionException,
    NeedFullyPledgedException,
    NeedNotFoundException,
    PermissionDeniedException,
    PledgeNotFoundException,
    PledgePendingAlreadyExistsException,
    ShelterNotFoundException,
)
from src.models.need_model import Need, NeedPriority
from src.models.pledge_model import PledgeStatus
from src.models.user_model import User, UserRole



# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_pledge_repo():
    return AsyncMock()


@pytest.fixture
def mock_need_repo():
    return AsyncMock()


@pytest.fixture
def mock_shelter_repo():
    return AsyncMock()


@pytest.fixture
def mock_shelter_block_repo():
    repo = AsyncMock()
    repo.is_blocked.return_value = False
    return repo

@pytest.fixture
def mock_notification_service():
    return AsyncMock()


@pytest.fixture
def mock_user_repo():
    repo = AsyncMock()
    repo.get_by_id.return_value = User(
        id=str(uuid4()),
        full_name="Test Citizen",
        phone_number="0500000000",
        password_hash="hash",
        role=UserRole.CITIZEN,
    )
    return repo


@pytest.fixture
def pledge_service(mock_pledge_repo, mock_need_repo, mock_shelter_repo, mock_shelter_block_repo, mock_user_repo, mock_notification_service):
    session = AsyncMock()
    session.__aenter__ = AsyncMock(return_value=session)
    session.begin = MagicMock(return_value=AsyncMock())
    return PledgeService(
        repo=mock_pledge_repo,
        need_repo=mock_need_repo,
        shelter_repo=mock_shelter_repo,
        shelter_block_repo=mock_shelter_block_repo,
        user_repo=mock_user_repo,
        notification_service=mock_notification_service,
        session_maker=MagicMock(return_value=session),
    )


# ------------------------------
# Valid DTO
# ------------------------------
valid_pledge_dto = CreatePledgeRequestDTO(
    quantity=5,
    deadline=date.today() + timedelta(days=30),
)


# ------------------------------
# DTO Validation
# ------------------------------
async def test_create_pledge_invalid_quantity():
    with pytest.raises(ValidationError):
        CreatePledgeRequestDTO(
            quantity=0,
            deadline=date.today() + timedelta(days=10),
        )


async def test_create_pledge_past_deadline():
    with pytest.raises(ValidationError):
        CreatePledgeRequestDTO(
            quantity=5,
            deadline=date.today() - timedelta(days=1),
        )


async def test_create_pledge_today_deadline():
    with pytest.raises(ValidationError):
        CreatePledgeRequestDTO(
            quantity=5,
            deadline=date.today(),
        )


# ------------------------------
# create_pledge — happy path
# ------------------------------
async def test_create_pledge_success(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo
):
    citizen_id = uuid4()
    shelter_id = uuid4()
    manager_id = uuid4()
    need_id = uuid4()

    pledge_service.user_repo.get_by_id.return_value = User(
        id=str(citizen_id),
        full_name="Test Citizen",
        phone_number="0500000000",
        password_hash="hash",
        role=UserRole.CITIZEN,
    )
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id), name="Test Shelter"
    )
    mock_need_repo.get_by_id_for_update.return_value = Need(
        id=str(need_id),
        title="Need",
        description="Need description",
        category_id=str(uuid4()),
        shelter_id=str(shelter_id),
        quantity_needed=10,
        current_quantity=0,
        quantity_pledged=0,
        priority=NeedPriority.NORMAL,
    )
    mock_pledge_repo.create.return_value = SimpleNamespace(
        id=str(uuid4()),
        citizen_id=str(citizen_id),
        need_id=str(need_id),
        quantity=valid_pledge_dto.quantity,
        status=PledgeStatus.ACTIVE,
        deadline=valid_pledge_dto.deadline,
        citizen=SimpleNamespace(full_name="Test Citizen", phone_number="0500000000"),
        need=SimpleNamespace(title="Need"),
    )

    result = await pledge_service.create_pledge(shelter_id, need_id, citizen_id, valid_pledge_dto)

    assert isinstance(result, PledgesListResponseDTO)
    assert len(result.pledges) == 1
    assert isinstance(result.pledges[0], PledgeResponseDTO)
    assert result.pledges[0].quantity == valid_pledge_dto.quantity
    assert result.pledges[0].status == PledgeStatus.ACTIVE
    assert result.pledges[0].deadline == valid_pledge_dto.deadline
    assert result.pledges[0].citizen_id == citizen_id
    assert result.pledges[0].need_id == need_id
    mock_need_repo.update.assert_awaited_once()


async def test_create_pledge_with_overflow(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo
):
    shelter_id = uuid4()
    need_id = uuid4()
    citizen_id = uuid4()
    manager_id = uuid4()

    pledge_service.user_repo.get_by_id.return_value = User(
        id=str(citizen_id),
        full_name="Test Citizen",
        phone_number="0500000000",
        password_hash="hash",
        role=UserRole.CITIZEN,
    )
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id), name="Test Shelter"
    )
    mock_need_repo.get_by_id_for_update.return_value = Need(
        id=str(need_id),
        title="Need",
        description="Need description",
        category_id=str(uuid4()),
        shelter_id=str(shelter_id),
        quantity_needed=10,
        current_quantity=0,
        quantity_pledged=8,  # only 2 remaining
        priority=NeedPriority.NORMAL,
    )
    mock_pledge_repo.get_pending_pledge_for_need.return_value = None
    mock_pledge_repo.create.side_effect = [
        SimpleNamespace(
            id=str(uuid4()),
            citizen_id=str(citizen_id),
            need_id=str(need_id),
            quantity=2,
            status=PledgeStatus.ACTIVE,
            deadline=valid_pledge_dto.deadline,
            citizen=SimpleNamespace(full_name="Test Citizen", phone_number="0500000000"),
            need=SimpleNamespace(title="Need"),
        ),
        SimpleNamespace(
            id=str(uuid4()),
            citizen_id=str(citizen_id),
            need_id=str(need_id),
            quantity=3,
            status=PledgeStatus.PENDING,
            deadline=valid_pledge_dto.deadline,
            citizen=SimpleNamespace(full_name="Test Citizen", phone_number="0500000000"),
            need=SimpleNamespace(title="Need"),
        ),
    ]

    dto = CreatePledgeRequestDTO(quantity=5, deadline=date.today() + timedelta(days=30))
    result = await pledge_service.create_pledge(shelter_id, need_id, citizen_id, dto)

    assert isinstance(result, PledgesListResponseDTO)
    assert len(result.pledges) == 2
    assert result.pledges[0].status == PledgeStatus.ACTIVE
    assert result.pledges[0].quantity == 2
    assert result.pledges[1].status == PledgeStatus.PENDING
    assert result.pledges[1].quantity == 3
    mock_need_repo.update.assert_awaited_once()


# ------------------------------
# create_pledge — error paths
# ------------------------------
async def test_create_pledge_shelter_not_found(pledge_service, mock_shelter_repo):
    mock_shelter_repo.get_by_id.return_value = None

    with pytest.raises(ShelterNotFoundException):
        await pledge_service.create_pledge(uuid4(), uuid4(), uuid4(), valid_pledge_dto)


async def test_create_pledge_need_not_found(pledge_service, mock_shelter_repo, mock_need_repo):
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(id=str(shelter_id))
    mock_need_repo.get_by_id_for_update.return_value = None

    with pytest.raises(NeedNotFoundException):
        await pledge_service.create_pledge(shelter_id, uuid4(), uuid4(), valid_pledge_dto)


async def test_create_pledge_need_wrong_shelter(pledge_service, mock_shelter_repo, mock_need_repo):
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(id=str(shelter_id))
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(uuid4()),
        shelter_id=str(uuid4()),  # belongs to a different shelter
        quantity_pledged=0,
    )

    with pytest.raises(NeedNotFoundException):
        await pledge_service.create_pledge(shelter_id, uuid4(), uuid4(), valid_pledge_dto)


async def test_create_pledge_need_fully_pledged(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    shelter_id = uuid4()
    need_id = uuid4()

    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(id=str(shelter_id))
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
        quantity_needed=10,
        current_quantity=5,
        quantity_pledged=5,
    )

    with pytest.raises(NeedFullyPledgedException):
        await pledge_service.create_pledge(shelter_id, need_id, uuid4(), valid_pledge_dto)

    mock_pledge_repo.create.assert_not_awaited()
    mock_need_repo.update.assert_not_awaited()



async def test_create_pledge_citizen_blocked_raises_exception(
    pledge_service, mock_shelter_block_repo
):
    mock_shelter_block_repo.is_blocked.return_value = True

    with pytest.raises(CitizenBlockedAtShelterException):
        await pledge_service.create_pledge(uuid4(), uuid4(), uuid4(), valid_pledge_dto)

async def test_create_pledge_pending_already_exists(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    shelter_id = uuid4()
    need_id = uuid4()

    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(id=str(shelter_id))
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
        quantity_needed=10,
        current_quantity=0,
        quantity_pledged=8,  # 2 remaining, pledge quantity=5 → overflow path
    )
    mock_pledge_repo.get_pending_pledge_for_need.return_value = SimpleNamespace(
        id=str(uuid4()),
        need_id=str(need_id),
        status=PledgeStatus.PENDING,
    )

    dto = CreatePledgeRequestDTO(quantity=5, deadline=date.today() + timedelta(days=30))
    with pytest.raises(PledgePendingAlreadyExistsException):
        await pledge_service.create_pledge(shelter_id, need_id, uuid4(), dto)

    mock_pledge_repo.create.assert_not_awaited()


# ------------------------------
# get_shelter_pledges_for_management
# ------------------------------
async def test_get_shelter_pledges_for_management_success(
    pledge_service, mock_shelter_repo, mock_pledge_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    future = date.today() + timedelta(days=10)

    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id),
        manager_id=str(manager_id),
    )
    mock_pledge_repo.get_all_pledges_for_shelter.return_value = (
        [
            SimpleNamespace(
                id=str(uuid4()),
                citizen_id=str(uuid4()),
                need_id=str(need_id),
                quantity=3,
                status=PledgeStatus.ACTIVE,
                deadline=future,
                citizen=SimpleNamespace(full_name="Citizen", phone_number="0500000000"),
                need=SimpleNamespace(title="Need"),
            )
        ],
        1,
    )

    result = await pledge_service.get_shelter_pledges_for_management(
        shelter_id, manager_id, page=1, limit=20
    )

    assert isinstance(result, MyShelterPledgesListResponseDTO)
    assert result.total == 1
    assert len(result.pledges) == 1
    assert result.pledges[0].status == PledgeStatus.ACTIVE


async def test_get_shelter_pledges_for_management_shelter_not_found(
    pledge_service, mock_shelter_repo
):
    mock_shelter_repo.get_by_id.return_value = None

    with pytest.raises(ShelterNotFoundException):
        await pledge_service.get_shelter_pledges_for_management(uuid4(), uuid4())


async def test_get_shelter_pledges_for_management_permission_denied(
    pledge_service, mock_shelter_repo
):
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id),
        manager_id=str(uuid4()),  # different manager
    )

    with pytest.raises(PermissionDeniedException):
        await pledge_service.get_shelter_pledges_for_management(shelter_id, uuid4())


async def test_get_my_shelter_contributors_success(
    pledge_service, mock_shelter_repo, mock_pledge_repo
):
    manager_id = uuid4()
    citizen_id = uuid4()
    shelter_id = uuid4()

    mock_shelter_repo.get_by_manager_id.return_value = SimpleNamespace(
        id=str(shelter_id),
        manager_id=str(manager_id),
    )
    mock_pledge_repo.get_status_counts_by_shelter_id.return_value = [
        (str(citizen_id), "Citizen One", "0500000000", True, PledgeStatus.ACTIVE, 2),
        (str(citizen_id), "Citizen One", "0500000000", True, PledgeStatus.EXPIRED, 1),
    ]

    result = await pledge_service.get_my_shelter_contributors(manager_id)

    assert len(result.contributors) == 1
    assert result.contributors[0].id == citizen_id
    assert result.contributors[0].full_name == "Citizen One"
    assert result.contributors[0].phone_number == "0500000000"
    assert result.contributors[0].is_blocked is True
    assert result.contributors[0].pledge_counts.active == 2
    assert result.contributors[0].pledge_counts.expired == 1
    assert result.contributors[0].pledge_counts.pending == 0


async def test_get_my_shelter_contributors_shelter_not_found(
    pledge_service, mock_shelter_repo
):
    mock_shelter_repo.get_by_manager_id.return_value = None

    with pytest.raises(ShelterNotFoundException):
        await pledge_service.get_my_shelter_contributors(uuid4())


# ------------------------------
# get_my_pledges_for_shelter
# ------------------------------
async def test_get_my_pledges_for_shelter_success(
    pledge_service, mock_shelter_repo, mock_pledge_repo
):
    citizen_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    future = date.today() + timedelta(days=10)

    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(id=str(shelter_id))
    mock_pledge_repo.get_citizen_pledges_for_shelter.return_value = (
        [
            SimpleNamespace(
                id=str(uuid4()),
                citizen_id=str(citizen_id),
                need_id=str(need_id),
                quantity=4,
                status=PledgeStatus.ACTIVE,
                deadline=future,
                citizen=SimpleNamespace(full_name="Test Citizen", phone_number="0500000000"),
                need=SimpleNamespace(title="Need"),
            )
        ],
        1,
    )

    result = await pledge_service.get_my_pledges_for_shelter(
        shelter_id, citizen_id, page=1, limit=20
    )

    assert isinstance(result, MyShelterPledgesListResponseDTO)
    assert result.total == 1
    assert result.pledges[0].citizen_id == citizen_id


async def test_get_my_pledges_for_shelter_shelter_not_found(
    pledge_service, mock_shelter_repo
):
    mock_shelter_repo.get_by_id.return_value = None

    with pytest.raises(ShelterNotFoundException):
        await pledge_service.get_my_pledges_for_shelter(uuid4(), uuid4())



# ------------------------------
# Helpers for update_pledge_status
# ------------------------------
def _make_shelter(shelter_id, manager_id):
    return SimpleNamespace(id=str(shelter_id), manager_id=str(manager_id), name="Test Shelter")


def _make_need(need_id, shelter_id):
    return SimpleNamespace(id=str(need_id), shelter_id=str(shelter_id), title="Water bottles")


def _make_pledge(pledge_id, need_id, citizen_id, status, quantity=3):
    return SimpleNamespace(
        id=str(pledge_id),
        citizen_id=str(citizen_id),
        need_id=str(need_id),
        quantity=quantity,
        status=status,
    )


# ------------------------------
# update_pledge_status — happy paths
# ------------------------------
async def test_update_pledge_status_manager_approve_pending(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    shelter_id, need_id, pledge_id, manager_id = uuid4(), uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, manager_id)
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, uuid4(), PledgeStatus.PENDING
    )
    mock_pledge_repo.get_by_id.return_value = SimpleNamespace(
        id=str(pledge_id), status=PledgeStatus.ACTIVE
    )

    result = await pledge_service.update_pledge_status(
        shelter_id, need_id, pledge_id, PledgeStatus.ACTIVE, manager_id, UserRole.MANAGER
    )

    assert isinstance(result, PledgeStatusResponseDTO)
    assert result.status == PledgeStatus.ACTIVE
    mock_pledge_repo.set_status.assert_awaited_once_with(ANY, pledge_id, PledgeStatus.ACTIVE)
    mock_need_repo.update.assert_awaited_once()  # quantity_pledged += quantity


async def test_update_pledge_status_manager_fulfill_active(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    shelter_id, need_id, pledge_id, manager_id = uuid4(), uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, manager_id)
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, uuid4(), PledgeStatus.ACTIVE
    )
    mock_pledge_repo.get_by_id.return_value = SimpleNamespace(
        id=str(pledge_id), status=PledgeStatus.FULFILLED
    )

    result = await pledge_service.update_pledge_status(
        shelter_id, need_id, pledge_id, PledgeStatus.FULFILLED, manager_id, UserRole.MANAGER
    )

    assert result.status == PledgeStatus.FULFILLED
    mock_need_repo.update.assert_awaited_once()  # quantity_pledged - qty, current_quantity + qty


async def test_update_pledge_status_manager_decline_pending(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    shelter_id, need_id, pledge_id, manager_id = uuid4(), uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, manager_id)
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, uuid4(), PledgeStatus.PENDING
    )
    mock_pledge_repo.get_by_id.return_value = SimpleNamespace(
        id=str(pledge_id), status=PledgeStatus.DECLINED
    )

    result = await pledge_service.update_pledge_status(
        shelter_id, need_id, pledge_id, PledgeStatus.DECLINED, manager_id, UserRole.MANAGER
    )

    assert result.status == PledgeStatus.DECLINED
    mock_need_repo.update.assert_not_awaited()  # PENDING → DECLINED has no quantity side-effects


async def test_update_pledge_status_citizen_cancel_active(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    shelter_id, need_id, pledge_id, citizen_id = uuid4(), uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, uuid4())
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, citizen_id, PledgeStatus.ACTIVE
    )
    mock_pledge_repo.get_by_id.return_value = SimpleNamespace(
        id=str(pledge_id), status=PledgeStatus.CANCELLED
    )

    result = await pledge_service.update_pledge_status(
        shelter_id, need_id, pledge_id, PledgeStatus.CANCELLED, citizen_id, UserRole.CITIZEN
    )

    assert result.status == PledgeStatus.CANCELLED
    mock_need_repo.update.assert_awaited_once()  # quantity_pledged -= quantity


# ------------------------------
# update_pledge_status — error paths
# ------------------------------
async def test_update_pledge_status_shelter_not_found(pledge_service, mock_shelter_repo):
    mock_shelter_repo.get_by_id.return_value = None

    with pytest.raises(ShelterNotFoundException):
        await pledge_service.update_pledge_status(
            uuid4(), uuid4(), uuid4(), PledgeStatus.ACTIVE, uuid4(), UserRole.MANAGER
        )


async def test_update_pledge_status_need_not_found(
    pledge_service, mock_shelter_repo, mock_need_repo
):
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, uuid4())
    mock_need_repo.get_by_id_for_update.return_value = None

    with pytest.raises(NeedNotFoundException):
        await pledge_service.update_pledge_status(
            shelter_id, uuid4(), uuid4(), PledgeStatus.ACTIVE, uuid4(), UserRole.MANAGER
        )


async def test_update_pledge_status_need_wrong_shelter(
    pledge_service, mock_shelter_repo, mock_need_repo
):
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, uuid4())
    mock_need_repo.get_by_id_for_update.return_value = _make_need(uuid4(), uuid4())  # different shelter

    with pytest.raises(NeedNotFoundException):
        await pledge_service.update_pledge_status(
            shelter_id, uuid4(), uuid4(), PledgeStatus.ACTIVE, uuid4(), UserRole.MANAGER
        )


async def test_update_pledge_status_pledge_not_found(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    shelter_id, need_id = uuid4(), uuid4()
    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, uuid4())
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = None

    with pytest.raises(PledgeNotFoundException):
        await pledge_service.update_pledge_status(
            shelter_id, need_id, uuid4(), PledgeStatus.ACTIVE, uuid4(), UserRole.MANAGER
        )


async def test_update_pledge_status_manager_wrong_shelter_raises_permission_denied(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    shelter_id, need_id, pledge_id, manager_id = uuid4(), uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, uuid4())  # different manager
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, uuid4(), PledgeStatus.PENDING
    )

    with pytest.raises(PermissionDeniedException):
        await pledge_service.update_pledge_status(
            shelter_id, need_id, pledge_id, PledgeStatus.ACTIVE, manager_id, UserRole.MANAGER
        )


async def test_update_pledge_status_citizen_wrong_pledge_raises_permission_denied(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    shelter_id, need_id, pledge_id, citizen_id = uuid4(), uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, uuid4())
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, uuid4(), PledgeStatus.ACTIVE  # owned by a different citizen
    )

    with pytest.raises(PermissionDeniedException):
        await pledge_service.update_pledge_status(
            shelter_id, need_id, pledge_id, PledgeStatus.CANCELLED, citizen_id, UserRole.CITIZEN
        )


async def test_update_pledge_status_invalid_transition(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    shelter_id, need_id, pledge_id, manager_id = uuid4(), uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, manager_id)
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, uuid4(), PledgeStatus.ACTIVE
    )

    with pytest.raises(InvalidPledgeStatusTransitionException):
        await pledge_service.update_pledge_status(
            shelter_id, need_id, pledge_id, PledgeStatus.DECLINED, manager_id, UserRole.MANAGER
        )


async def test_update_pledge_status_blocked_citizen_raises_exception(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo, mock_shelter_block_repo
):
    shelter_id, need_id, pledge_id, citizen_id = uuid4(), uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, uuid4())
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, citizen_id, PledgeStatus.ACTIVE
    )
    mock_shelter_block_repo.is_blocked.return_value = True

    with pytest.raises(CitizenBlockedAtShelterException):
        await pledge_service.update_pledge_status(
            shelter_id, need_id, pledge_id, PledgeStatus.CANCELLED, citizen_id, UserRole.CITIZEN
        )


async def test_update_pledge_status_citizen_cancel_pending(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    shelter_id, need_id, pledge_id, citizen_id = uuid4(), uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, uuid4())
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, citizen_id, PledgeStatus.PENDING
    )
    mock_pledge_repo.get_by_id.return_value = SimpleNamespace(
        id=str(pledge_id), status=PledgeStatus.CANCELLED
    )

    result = await pledge_service.update_pledge_status(
        shelter_id, need_id, pledge_id, PledgeStatus.CANCELLED, citizen_id, UserRole.CITIZEN
    )

    assert result.status == PledgeStatus.CANCELLED
    mock_need_repo.update.assert_not_awaited()  # PENDING → CANCELLED has no quantity side-effects


# ------------------------------
# expire_overdue_pledges
# ------------------------------
async def test_expire_overdue_pledges_no_rows(pledge_service, mock_pledge_repo):
    mock_pledge_repo.get_active_expired_pledges.return_value = []

    result = await pledge_service.expire_overdue_pledges()

    assert result == 0
    mock_pledge_repo.set_status.assert_not_awaited()


async def test_expire_overdue_pledges_active_pledge(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_block_repo
):
    shelter_id, citizen_id, need_id, pledge_id = uuid4(), uuid4(), uuid4(), uuid4()
    pledge = SimpleNamespace(
        id=str(pledge_id),
        citizen_id=str(citizen_id),
        need_id=str(need_id),
        quantity=3,
        status=PledgeStatus.ACTIVE,
        citizen=None,
        need=None,
    )
    mock_pledge_repo.get_active_expired_pledges.return_value = [(pledge, str(shelter_id))]

    result = await pledge_service.expire_overdue_pledges()

    assert result == 1
    mock_pledge_repo.set_status.assert_awaited_once_with(ANY, pledge_id, PledgeStatus.EXPIRED)
    mock_need_repo.update.assert_awaited_once()  # quantity_pledged decremented


async def test_expire_overdue_pledges_pending_pledge(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_block_repo
):
    shelter_id, citizen_id, need_id, pledge_id = uuid4(), uuid4(), uuid4(), uuid4()
    pledge = SimpleNamespace(
        id=str(pledge_id),
        citizen_id=str(citizen_id),
        need_id=str(need_id),
        quantity=3,
        status=PledgeStatus.PENDING,
        citizen=None,
        need=None,
    )
    mock_pledge_repo.get_active_expired_pledges.return_value = [(pledge, str(shelter_id))]

    result = await pledge_service.expire_overdue_pledges()

    assert result == 1
    mock_pledge_repo.set_status.assert_awaited_once_with(ANY, pledge_id, PledgeStatus.DECLINED)
    mock_need_repo.update.assert_not_awaited()  # PENDING → DECLINED has no quantity side-effects

# ──────────────────────────────────────────────────────────────────────────────
# Notification tests
# ──────────────────────────────────────────────────────────────────────────────

async def test_create_pledge_sends_citizen_and_manager_notifications(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo, mock_notification_service
):
    citizen_id = uuid4()
    shelter_id = uuid4()
    manager_id = uuid4()
    need_id = uuid4()

    pledge_service.user_repo.get_by_id.return_value = User(
        id=str(citizen_id),
        full_name="Jane Citizen",
        phone_number="0501111111",
        password_hash="hash",
        role=UserRole.CITIZEN,
    )
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id), name="Main Shelter"
    )
    mock_need_repo.get_by_id_for_update.return_value = Need(
        id=str(need_id),
        title="Blankets",
        description="desc",
        category_id=str(uuid4()),
        shelter_id=str(shelter_id),
        quantity_needed=10,
        current_quantity=0,
        quantity_pledged=0,
        priority=NeedPriority.NORMAL,
    )
    mock_pledge_repo.create.return_value = SimpleNamespace(
        id=str(uuid4()),
        citizen_id=str(citizen_id),
        need_id=str(need_id),
        quantity=5,
        status=PledgeStatus.ACTIVE,
        deadline=valid_pledge_dto.deadline,
        citizen=SimpleNamespace(full_name="Jane Citizen", phone_number="0501111111"),
        need=SimpleNamespace(title="Blankets"),
    )

    await pledge_service.create_pledge(shelter_id, need_id, citizen_id, valid_pledge_dto)

    # one call for citizen, one for manager
    assert mock_notification_service.send_whatsapp_message.await_count == 2


async def test_create_pledge_no_manager_notification_when_manager_missing(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo, mock_notification_service
):
    citizen_id = uuid4()
    shelter_id = uuid4()
    manager_id = uuid4()
    need_id = uuid4()

    # citizen found, manager not found
    pledge_service.user_repo.get_by_id.side_effect = [
        User(id=str(citizen_id), full_name="Jane", phone_number="0501111111",
             password_hash="hash", role=UserRole.CITIZEN),
        None,  # manager lookup returns None
    ]
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id), name="Main Shelter"
    )
    mock_need_repo.get_by_id_for_update.return_value = Need(
        id=str(need_id), title="Blankets", description="desc",
        category_id=str(uuid4()), shelter_id=str(shelter_id),
        quantity_needed=10, current_quantity=0, quantity_pledged=0,
        priority=NeedPriority.NORMAL,
    )
    mock_pledge_repo.create.return_value = SimpleNamespace(
        id=str(uuid4()), citizen_id=str(citizen_id), need_id=str(need_id),
        quantity=5, status=PledgeStatus.ACTIVE, deadline=valid_pledge_dto.deadline,
        citizen=SimpleNamespace(full_name="Jane", phone_number="0501111111"),
        need=SimpleNamespace(title="Blankets"),
    )

    await pledge_service.create_pledge(shelter_id, need_id, citizen_id, valid_pledge_dto)

    # only citizen notification sent
    assert mock_notification_service.send_whatsapp_message.await_count == 1


async def test_update_pledge_status_manager_approve_sends_notifications(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo, mock_notification_service
):
    shelter_id, need_id, pledge_id, manager_id, citizen_id = (
        uuid4(), uuid4(), uuid4(), uuid4(), uuid4()
    )

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, manager_id)
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, citizen_id, PledgeStatus.PENDING
    )

    await pledge_service.update_pledge_status(
        shelter_id, need_id, pledge_id, PledgeStatus.ACTIVE, manager_id, UserRole.MANAGER
    )

    # citizen + manager both notified
    assert mock_notification_service.send_whatsapp_message.await_count == 2


async def test_update_pledge_status_manager_decline_sends_notifications(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo, mock_notification_service
):
    shelter_id, need_id, pledge_id, manager_id, citizen_id = (
        uuid4(), uuid4(), uuid4(), uuid4(), uuid4()
    )

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, manager_id)
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, citizen_id, PledgeStatus.PENDING
    )

    await pledge_service.update_pledge_status(
        shelter_id, need_id, pledge_id, PledgeStatus.DECLINED, manager_id, UserRole.MANAGER
    )

    assert mock_notification_service.send_whatsapp_message.await_count == 2


async def test_update_pledge_status_citizen_cancel_sends_notifications(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo, mock_notification_service
):
    shelter_id, need_id, pledge_id, citizen_id = uuid4(), uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, uuid4())
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, citizen_id, PledgeStatus.ACTIVE
    )

    await pledge_service.update_pledge_status(
        shelter_id, need_id, pledge_id, PledgeStatus.CANCELLED, citizen_id, UserRole.CITIZEN
    )

    assert mock_notification_service.send_whatsapp_message.await_count == 2


async def test_expire_overdue_pledges_sends_citizen_and_manager_notifications(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo, mock_notification_service
):
    shelter_id, citizen_id, need_id, pledge_id = uuid4(), uuid4(), uuid4(), uuid4()
    manager_id = uuid4()

    pledge = SimpleNamespace(
        id=str(pledge_id),
        citizen_id=str(citizen_id),
        need_id=str(need_id),
        quantity=3,
        status=PledgeStatus.ACTIVE,
        citizen=SimpleNamespace(full_name="John Citizen", phone_number="0501234567"),
        need=SimpleNamespace(title="Food packs"),
    )
    mock_pledge_repo.get_active_expired_pledges.return_value = [(pledge, str(shelter_id))]
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id), name="Shelter One"
    )
    pledge_service.user_repo.get_by_id.return_value = User(
        id=str(manager_id), full_name="Manager", phone_number="0509999999",
        password_hash="hash", role=UserRole.MANAGER,
    )

    await pledge_service.expire_overdue_pledges()

    # citizen + manager notified for the one pledge
    assert mock_notification_service.send_whatsapp_message.await_count == 2


async def test_expire_overdue_pledges_no_notifications_when_citizen_missing(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo, mock_notification_service
):
    shelter_id, citizen_id, need_id, pledge_id = uuid4(), uuid4(), uuid4(), uuid4()

    pledge = SimpleNamespace(
        id=str(pledge_id),
        citizen_id=str(citizen_id),
        need_id=str(need_id),
        quantity=3,
        status=PledgeStatus.ACTIVE,
        citizen=None,  # no relationship loaded
        need=None,
    )
    mock_pledge_repo.get_active_expired_pledges.return_value = [(pledge, str(shelter_id))]

    await pledge_service.expire_overdue_pledges()

    mock_notification_service.send_whatsapp_message.assert_not_awaited()


async def test_update_pledge_status_manager_fulfill_sends_notifications(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo, mock_notification_service
):
    shelter_id, need_id, pledge_id, manager_id, citizen_id = (
        uuid4(), uuid4(), uuid4(), uuid4(), uuid4()
    )

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, manager_id)
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, citizen_id, PledgeStatus.ACTIVE
    )

    await pledge_service.update_pledge_status(
        shelter_id, need_id, pledge_id, PledgeStatus.FULFILLED, manager_id, UserRole.MANAGER
    )

    assert mock_notification_service.send_whatsapp_message.await_count == 2


async def test_expire_overdue_pledges_pending_declined_sends_notifications(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo, mock_notification_service
):
    shelter_id, citizen_id, need_id, pledge_id, manager_id = (
        uuid4(), uuid4(), uuid4(), uuid4(), uuid4()
    )

    pledge = SimpleNamespace(
        id=str(pledge_id),
        citizen_id=str(citizen_id),
        need_id=str(need_id),
        quantity=2,
        status=PledgeStatus.PENDING,
        citizen=SimpleNamespace(full_name="Jane Citizen", phone_number="0501234567"),
        need=SimpleNamespace(title="Blankets"),
    )
    mock_pledge_repo.get_active_expired_pledges.return_value = [(pledge, str(shelter_id))]
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id), name="Shelter One"
    )
    pledge_service.user_repo.get_by_id.return_value = User(
        id=str(manager_id), full_name="Manager", phone_number="0509999999",
        password_hash="hash", role=UserRole.MANAGER,
    )

    await pledge_service.expire_overdue_pledges()

    assert mock_notification_service.send_whatsapp_message.await_count == 2


async def test_update_pledge_status_no_notification_when_citizen_not_found(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo, mock_notification_service
):
    shelter_id, need_id, pledge_id, manager_id, citizen_id = (
        uuid4(), uuid4(), uuid4(), uuid4(), uuid4()
    )

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, manager_id)
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, citizen_id, PledgeStatus.PENDING
    )
    pledge_service.user_repo.get_by_id.return_value = None  # both citizen and manager not found

    await pledge_service.update_pledge_status(
        shelter_id, need_id, pledge_id, PledgeStatus.ACTIVE, manager_id, UserRole.MANAGER
    )

    mock_notification_service.send_whatsapp_message.assert_not_awaited()


# ------------------------------
# update_pledge_status — missing invalid transition paths
# ------------------------------
async def test_update_pledge_status_manager_cannot_fulfill_pending(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    """PENDING → FULFILLED is not a valid manager transition (must go PENDING → ACTIVE first)."""
    shelter_id, need_id, pledge_id, manager_id = uuid4(), uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, manager_id)
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, uuid4(), PledgeStatus.PENDING
    )

    with pytest.raises(InvalidPledgeStatusTransitionException):
        await pledge_service.update_pledge_status(
            shelter_id, need_id, pledge_id, PledgeStatus.FULFILLED, manager_id, UserRole.MANAGER
        )


async def test_update_pledge_status_citizen_cannot_cancel_fulfilled(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    """FULFILLED → CANCELLED is not valid — the pledge is already done."""
    shelter_id, need_id, pledge_id, citizen_id = uuid4(), uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, uuid4())
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, citizen_id, PledgeStatus.FULFILLED
    )

    with pytest.raises(InvalidPledgeStatusTransitionException):
        await pledge_service.update_pledge_status(
            shelter_id, need_id, pledge_id, PledgeStatus.CANCELLED, citizen_id, UserRole.CITIZEN
        )


async def test_update_pledge_status_manager_cannot_act_on_fulfilled(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    """FULFILLED is a terminal state — no further transitions are valid for anyone."""
    shelter_id, need_id, pledge_id, manager_id = uuid4(), uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_id.return_value = _make_shelter(shelter_id, manager_id)
    mock_need_repo.get_by_id_for_update.return_value = _make_need(need_id, shelter_id)
    mock_pledge_repo.get_pledge_for_need.return_value = _make_pledge(
        pledge_id, need_id, uuid4(), PledgeStatus.FULFILLED
    )

    with pytest.raises(InvalidPledgeStatusTransitionException):
        await pledge_service.update_pledge_status(
            shelter_id, need_id, pledge_id, PledgeStatus.ACTIVE, manager_id, UserRole.MANAGER
        )
