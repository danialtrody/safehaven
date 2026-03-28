from types import SimpleNamespace
from unittest.mock import ANY, AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.services.pledge_service import PledgeService
from src.dto.pledge_dto import PledgeStatusResponseDTO
from src.exceptions import (
    CitizenBlockedAtShelterException,
    InvalidPledgeStatusTransitionException,
    NeedNotFoundException,
    PermissionDeniedException,
    PledgeNotFoundException,
    ShelterNotFoundException,
)
from src.models.pledge_model import PledgeStatus
from src.models.user_model import UserRole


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
    return AsyncMock()


@pytest.fixture
def pledge_service(mock_pledge_repo, mock_need_repo, mock_shelter_repo,
                   mock_shelter_block_repo, mock_user_repo, mock_notification_service):
    session = AsyncMock()
    session.__aenter__ = AsyncMock(return_value=session)
    session.begin = MagicMock(return_value=AsyncMock())
    return PledgeService(
        repo=mock_pledge_repo, need_repo=mock_need_repo, shelter_repo=mock_shelter_repo,
        shelter_block_repo=mock_shelter_block_repo, user_repo=mock_user_repo,
        notification_service=mock_notification_service,
        session_maker=MagicMock(return_value=session),
    )


# ------------------------------
# Helpers
# ------------------------------
def _make_shelter(shelter_id, manager_id):
    return SimpleNamespace(id=str(shelter_id), manager_id=str(manager_id), name="Test Shelter")


def _make_need(need_id, shelter_id):
    return SimpleNamespace(id=str(need_id), shelter_id=str(shelter_id), title="Water bottles")


def _make_pledge(pledge_id, need_id, citizen_id, status, quantity=3):
    return SimpleNamespace(
        id=str(pledge_id), citizen_id=str(citizen_id),
        need_id=str(need_id), quantity=quantity, status=status,
    )


# ------------------------------
# Happy paths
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
    mock_need_repo.update.assert_awaited_once()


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
    mock_need_repo.update.assert_awaited_once()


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
    mock_need_repo.update.assert_awaited_once()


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
# Error paths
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
    mock_need_repo.get_by_id_for_update.return_value = _make_need(uuid4(), uuid4())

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


async def test_update_pledge_status_manager_cannot_fulfill_pending(
    pledge_service, mock_shelter_repo, mock_need_repo, mock_pledge_repo
):
    """PENDING → FULFILLED is not a valid manager transition."""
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
    """FULFILLED → CANCELLED is not valid."""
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
    """FULFILLED is a terminal state."""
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
