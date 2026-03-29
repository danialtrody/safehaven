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
# expire_overdue_pledges — core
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
        id=str(pledge_id), citizen_id=str(citizen_id), need_id=str(need_id),
        quantity=3, status=PledgeStatus.ACTIVE, citizen=None, need=None,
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
        id=str(pledge_id), citizen_id=str(citizen_id), need_id=str(need_id),
        quantity=3, status=PledgeStatus.PENDING, citizen=None, need=None,
    )
    mock_pledge_repo.get_active_expired_pledges.return_value = [(pledge, str(shelter_id))]

    result = await pledge_service.expire_overdue_pledges()

    assert result == 1
    mock_pledge_repo.set_status.assert_awaited_once_with(ANY, pledge_id, PledgeStatus.DECLINED)
    mock_need_repo.update.assert_not_awaited()  # PENDING → DECLINED has no quantity side-effects


# ------------------------------
# expire_overdue_pledges — notifications
# ------------------------------
async def test_expire_overdue_pledges_sends_citizen_and_manager_notifications(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo, mock_notification_service
):
    shelter_id, citizen_id, need_id, pledge_id, manager_id = (
        uuid4(), uuid4(), uuid4(), uuid4(), uuid4()
    )
    pledge = SimpleNamespace(
        id=str(pledge_id), citizen_id=str(citizen_id), need_id=str(need_id),
        quantity=3, status=PledgeStatus.ACTIVE,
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

    assert mock_notification_service.send_whatsapp_message.await_count == 2


async def test_expire_overdue_pledges_no_notifications_when_citizen_missing(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo, mock_notification_service
):
    shelter_id, citizen_id, need_id, pledge_id = uuid4(), uuid4(), uuid4(), uuid4()
    pledge = SimpleNamespace(
        id=str(pledge_id), citizen_id=str(citizen_id), need_id=str(need_id),
        quantity=3, status=PledgeStatus.ACTIVE,
        citizen=None, need=None,  # no relationship loaded
    )
    mock_pledge_repo.get_active_expired_pledges.return_value = [(pledge, str(shelter_id))]

    await pledge_service.expire_overdue_pledges()

    mock_notification_service.send_whatsapp_message.assert_not_awaited()


async def test_expire_overdue_pledges_pending_declined_sends_notifications(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo, mock_notification_service
):
    shelter_id, citizen_id, need_id, pledge_id, manager_id = (
        uuid4(), uuid4(), uuid4(), uuid4(), uuid4()
    )
    pledge = SimpleNamespace(
        id=str(pledge_id), citizen_id=str(citizen_id), need_id=str(need_id),
        quantity=2, status=PledgeStatus.PENDING,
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
