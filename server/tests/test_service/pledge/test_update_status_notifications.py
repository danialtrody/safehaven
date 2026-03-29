from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.services.pledge_service import PledgeService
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
# Notification tests
# ------------------------------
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
    pledge_service.user_repo.get_by_id.return_value = None  # both lookups return None

    await pledge_service.update_pledge_status(
        shelter_id, need_id, pledge_id, PledgeStatus.ACTIVE, manager_id, UserRole.MANAGER
    )

    mock_notification_service.send_whatsapp_message.assert_not_awaited()
