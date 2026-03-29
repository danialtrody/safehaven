from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import ANY, AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.services.pledge_service import PledgeService
from src.models.pledge_model import PledgeStatus
from src.models.user_model import User, UserRole


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_pledge_repo():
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
def pledge_service(mock_pledge_repo, mock_shelter_block_repo,
                   mock_user_repo, mock_notification_service):
    session = AsyncMock()
    session.__aenter__ = AsyncMock(return_value=session)
    session.begin = MagicMock(return_value=AsyncMock())
    return PledgeService(
        repo=mock_pledge_repo, need_repo=AsyncMock(), shelter_repo=AsyncMock(),
        shelter_block_repo=mock_shelter_block_repo, user_repo=mock_user_repo,
        notification_service=mock_notification_service,
        session_maker=MagicMock(return_value=session),
    )


# ------------------------------
# Helper
# ------------------------------
def _make_reminder_pledge(citizen_id, shelter_id, manager_id):
    return SimpleNamespace(
        id=str(uuid4()),
        citizen_id=str(citizen_id),
        shelter_id=str(shelter_id),
        quantity=5,
        status=PledgeStatus.ACTIVE,
        deadline=date.today() + timedelta(days=2),
        citizen=SimpleNamespace(full_name="John Doe", phone_number="0500000001"),
        need=SimpleNamespace(title="Water Bottles"),
        shelter=SimpleNamespace(name="Safe Shelter", manager_id=str(manager_id)),
    )


# ------------------------------
# Tests
# ------------------------------
async def test_send_deadline_reminders_sends_notifications(
    pledge_service, mock_pledge_repo, mock_user_repo, mock_notification_service
):
    citizen_id, shelter_id, manager_id = uuid4(), uuid4(), uuid4()

    mock_pledge_repo.get_pledges_expiring_on.return_value = [
        _make_reminder_pledge(citizen_id, shelter_id, manager_id)
    ]
    mock_user_repo.get_by_id.return_value = User(
        id=str(manager_id), full_name="Manager Name",
        phone_number="0500000002", password_hash="hash", role=UserRole.MANAGER,
    )

    result = await pledge_service.send_deadline_reminders(days_ahead=2)

    assert result == 1
    assert mock_notification_service.send_whatsapp_message.await_count == 2
    mock_pledge_repo.get_pledges_expiring_on.assert_awaited_once_with(
        ANY, date.today() + timedelta(days=2)
    )


async def test_send_deadline_reminders_no_pledges(
    pledge_service, mock_pledge_repo, mock_notification_service
):
    mock_pledge_repo.get_pledges_expiring_on.return_value = []

    result = await pledge_service.send_deadline_reminders(days_ahead=2)

    assert result == 0
    mock_notification_service.send_whatsapp_message.assert_not_awaited()


async def test_send_deadline_reminders_skips_pledge_with_missing_relations(
    pledge_service, mock_pledge_repo, mock_notification_service
):
    """Pledges with missing citizen/need/shelter are silently skipped."""
    broken_pledge = SimpleNamespace(
        id=str(uuid4()), citizen=None, need=None, shelter=None,
        quantity=3, status=PledgeStatus.ACTIVE,
    )
    mock_pledge_repo.get_pledges_expiring_on.return_value = [broken_pledge]

    result = await pledge_service.send_deadline_reminders(days_ahead=2)

    assert result == 1
    mock_notification_service.send_whatsapp_message.assert_not_awaited()


async def test_send_deadline_reminders_no_manager_notification_when_manager_not_found(
    pledge_service, mock_pledge_repo, mock_user_repo, mock_notification_service
):
    citizen_id, shelter_id, manager_id = uuid4(), uuid4(), uuid4()
    mock_pledge_repo.get_pledges_expiring_on.return_value = [
        _make_reminder_pledge(citizen_id, shelter_id, manager_id)
    ]
    mock_user_repo.get_by_id.return_value = None  # manager not found

    result = await pledge_service.send_deadline_reminders(days_ahead=2)

    assert result == 1
    assert mock_notification_service.send_whatsapp_message.await_count == 1
