from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.services.pledge_service import PledgeService
from src.dto.pledge_dto import MyShelterPledgesListResponseDTO, PledgeResponseDTO
from src.exceptions import PermissionDeniedException, ShelterNotFoundException
from src.models.pledge_model import PledgeStatus
from src.models.user_model import User, UserRole


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_pledge_repo():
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
def pledge_service(mock_pledge_repo, mock_shelter_repo, mock_shelter_block_repo,
                   mock_user_repo, mock_notification_service):
    session = AsyncMock()
    session.__aenter__ = AsyncMock(return_value=session)
    session.begin = MagicMock(return_value=AsyncMock())
    return PledgeService(
        repo=mock_pledge_repo, need_repo=AsyncMock(), shelter_repo=mock_shelter_repo,
        shelter_block_repo=mock_shelter_block_repo, user_repo=mock_user_repo,
        notification_service=mock_notification_service,
        session_maker=MagicMock(return_value=session),
    )


# ------------------------------
# get_shelter_pledges_for_management
# ------------------------------
async def test_get_shelter_pledges_for_management_success(
    pledge_service, mock_shelter_repo, mock_pledge_repo
):
    manager_id, shelter_id, need_id = uuid4(), uuid4(), uuid4()
    future = date.today() + timedelta(days=10)

    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id),
    )
    mock_pledge_repo.get_all_pledges_for_shelter.return_value = (
        [SimpleNamespace(
            id=str(uuid4()), citizen_id=str(uuid4()), need_id=str(need_id),
            quantity=3, status=PledgeStatus.ACTIVE, deadline=future,
            citizen=SimpleNamespace(full_name="Citizen", phone_number="0500000000"),
            need=SimpleNamespace(title="Need"),
        )],
        1,
    )

    result = await pledge_service.get_shelter_pledges_for_management(
        shelter_id, manager_id, page=1, limit=20
    )

    assert isinstance(result, MyShelterPledgesListResponseDTO)
    assert result.total == 1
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
        id=str(shelter_id), manager_id=str(uuid4()),  # different manager
    )

    with pytest.raises(PermissionDeniedException):
        await pledge_service.get_shelter_pledges_for_management(shelter_id, uuid4())


# ------------------------------
# get_my_shelter_contributors
# ------------------------------
async def test_get_my_shelter_contributors_success(
    pledge_service, mock_shelter_repo, mock_pledge_repo
):
    manager_id, citizen_id, shelter_id = uuid4(), uuid4(), uuid4()

    mock_shelter_repo.get_by_manager_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id),
    )
    mock_pledge_repo.get_status_counts_by_shelter_id.return_value = [
        (str(citizen_id), "Citizen One", "0500000000", True, PledgeStatus.ACTIVE, 2),
        (str(citizen_id), "Citizen One", "0500000000", True, PledgeStatus.EXPIRED, 1),
    ]

    result = await pledge_service.get_my_shelter_contributors(manager_id)

    assert len(result.contributors) == 1
    assert result.contributors[0].id == citizen_id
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
    citizen_id, shelter_id, need_id = uuid4(), uuid4(), uuid4()
    future = date.today() + timedelta(days=10)

    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(id=str(shelter_id))
    mock_pledge_repo.get_citizen_pledges_for_shelter.return_value = (
        [SimpleNamespace(
            id=str(uuid4()), citizen_id=str(citizen_id), need_id=str(need_id),
            quantity=4, status=PledgeStatus.ACTIVE, deadline=future,
            citizen=SimpleNamespace(full_name="Test Citizen", phone_number="0500000000"),
            need=SimpleNamespace(title="Need"),
        )],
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
