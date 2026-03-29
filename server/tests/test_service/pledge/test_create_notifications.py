from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.services.pledge_service import PledgeService
from src.dto.pledge_dto import CreatePledgeRequestDTO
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
        id=str(uuid4()), full_name="Test Citizen",
        phone_number="0500000000", password_hash="hash", role=UserRole.CITIZEN,
    )
    return repo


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


valid_pledge_dto = CreatePledgeRequestDTO(
    quantity=5, deadline=date.today() + timedelta(days=30),
)


# ------------------------------
# Notification tests
# ------------------------------
async def test_create_pledge_sends_citizen_and_manager_notifications(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo, mock_notification_service
):
    citizen_id, shelter_id, manager_id, need_id = uuid4(), uuid4(), uuid4(), uuid4()

    pledge_service.user_repo.get_by_id.return_value = User(
        id=str(citizen_id), full_name="Jane Citizen",
        phone_number="0501111111", password_hash="hash", role=UserRole.CITIZEN,
    )
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id), name="Main Shelter"
    )
    mock_need_repo.get_by_id_for_update.return_value = Need(
        id=str(need_id), title="Blankets", description="desc", category_id=str(uuid4()),
        shelter_id=str(shelter_id), quantity_needed=10, current_quantity=0,
        quantity_pledged=0, priority=NeedPriority.NORMAL,
    )
    mock_pledge_repo.create.return_value = SimpleNamespace(
        id=str(uuid4()), citizen_id=str(citizen_id), need_id=str(need_id),
        quantity=5, status=PledgeStatus.ACTIVE, deadline=valid_pledge_dto.deadline,
        citizen=SimpleNamespace(full_name="Jane Citizen", phone_number="0501111111"),
        need=SimpleNamespace(title="Blankets"),
    )

    await pledge_service.create_pledge(shelter_id, need_id, citizen_id, valid_pledge_dto)

    assert mock_notification_service.send_whatsapp_message.await_count == 2


async def test_create_pledge_no_manager_notification_when_manager_missing(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo, mock_notification_service
):
    citizen_id, shelter_id, manager_id, need_id = uuid4(), uuid4(), uuid4(), uuid4()

    pledge_service.user_repo.get_by_id.side_effect = [
        User(id=str(citizen_id), full_name="Jane", phone_number="0501111111",
             password_hash="hash", role=UserRole.CITIZEN),
        None,  # manager lookup returns None
    ]
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id), name="Main Shelter"
    )
    mock_need_repo.get_by_id_for_update.return_value = Need(
        id=str(need_id), title="Blankets", description="desc", category_id=str(uuid4()),
        shelter_id=str(shelter_id), quantity_needed=10, current_quantity=0,
        quantity_pledged=0, priority=NeedPriority.NORMAL,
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
