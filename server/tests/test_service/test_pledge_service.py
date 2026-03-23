import pytest
from unittest.mock import AsyncMock
from types import SimpleNamespace
from uuid import uuid4
from datetime import date, timedelta

from src.services.pledge_service import PledgeService
from src.dto.pledge_dto import CreatePledgeRequestDTO, PledgeResponseDTO
from src.models.pledge_model import PledgeStatus


pytestmark = pytest.mark.asyncio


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
def pledge_service(mock_pledge_repo, mock_need_repo, mock_shelter_repo):
    return PledgeService(
        repo=mock_pledge_repo,
        need_repo=mock_need_repo,
        shelter_repo=mock_shelter_repo,
    )


# ------------------------------
# Valid DTO
# ------------------------------
valid_pledge_dto = CreatePledgeRequestDTO(
    quantity=5,
    deadline=date.today() + timedelta(days=30),
)


# ------------------------------
# Tests
# ------------------------------
async def test_create_pledge_success(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo
):
    citizen_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()

    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(id=str(shelter_id))
    mock_need_repo.get_by_id.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
        quantity_pledged=0,
    )
    mock_pledge_repo.create.return_value = SimpleNamespace(
        id=str(uuid4()),
        citizen_id=str(citizen_id),
        need_id=str(need_id),
        quantity=valid_pledge_dto.quantity,
        status=PledgeStatus.ACTIVE,
        deadline=valid_pledge_dto.deadline,
    )

    response = await pledge_service.create_pledge(shelter_id, need_id, citizen_id, valid_pledge_dto)

    assert isinstance(response, PledgeResponseDTO)
    assert response.quantity == valid_pledge_dto.quantity
    assert response.status == PledgeStatus.ACTIVE
    assert response.deadline == valid_pledge_dto.deadline
    assert response.citizen_id == citizen_id
    assert response.need_id == need_id
    mock_need_repo.update.assert_awaited_once()


async def test_create_pledge_shelter_not_found(pledge_service, mock_shelter_repo):
    mock_shelter_repo.get_by_id.return_value = None

    from src.exceptions import ShelterNotFoundException

    with pytest.raises(ShelterNotFoundException) as exc:
        await pledge_service.create_pledge(uuid4(), uuid4(), uuid4(), valid_pledge_dto)
    assert "Shelter not found" in str(exc.value)


async def test_create_pledge_need_not_found(pledge_service, mock_shelter_repo, mock_need_repo):
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(id=str(shelter_id))
    mock_need_repo.get_by_id.return_value = None

    from src.exceptions import NeedNotFoundException

    with pytest.raises(NeedNotFoundException) as exc:
        await pledge_service.create_pledge(shelter_id, uuid4(), uuid4(), valid_pledge_dto)
    assert "Need not found" in str(exc.value)


async def test_create_pledge_need_wrong_shelter(pledge_service, mock_shelter_repo, mock_need_repo):
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(id=str(shelter_id))
    mock_need_repo.get_by_id.return_value = SimpleNamespace(
        id=str(uuid4()),
        shelter_id=str(uuid4()),  # belongs to a different shelter
        quantity_pledged=0,
    )

    from src.exceptions import NeedNotFoundException

    with pytest.raises(NeedNotFoundException):
        await pledge_service.create_pledge(shelter_id, uuid4(), uuid4(), valid_pledge_dto)


async def test_create_pledge_invalid_quantity():
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        CreatePledgeRequestDTO(
            quantity=0,
            deadline=date.today() + timedelta(days=10),
        )


async def test_create_pledge_past_deadline():
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        CreatePledgeRequestDTO(
            quantity=5,
            deadline=date.today() - timedelta(days=1),
        )


async def test_create_pledge_today_deadline():
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        CreatePledgeRequestDTO(
            quantity=5,
            deadline=date.today(),
        )
