from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from pydantic import ValidationError

from src.services.pledge_service import PledgeService
from src.dto.pledge_dto import (
    CreatePledgeRequestDTO,
    PledgeResponseDTO,
    ReviewOverflowRequestDTO,
)
from src.exceptions import (
    InvalidOverflowQuantityException,
    NeedFullyPledgedException,
    NeedNotFoundException,
    PermissionDeniedException,
    PledgeNotFoundException,
    PledgeOverflowAlreadyReviewedException,
    ShelterNotFoundException,
)
from src.models.pledge_model import PledgeStatus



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
    session = AsyncMock()
    session.__aenter__ = AsyncMock(return_value=session)
    session.begin = MagicMock(return_value=AsyncMock())
    return PledgeService(
        repo=mock_pledge_repo,
        need_repo=mock_need_repo,
        shelter_repo=mock_shelter_repo,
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
# Tests
# ------------------------------
async def test_create_pledge_success(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo
):
    citizen_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()

    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(id=str(shelter_id))
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
        quantity_needed=10,
        current_quantity=0,
        quantity_pledged=0,
    )
    mock_pledge_repo.create.return_value = SimpleNamespace(
        id=str(uuid4()),
        citizen_id=str(citizen_id),
        need_id=str(need_id),
        quantity=valid_pledge_dto.quantity,
        overflow_quantity=0,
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

    with pytest.raises(ShelterNotFoundException) as exc:
        await pledge_service.create_pledge(uuid4(), uuid4(), uuid4(), valid_pledge_dto)
    assert "Shelter not found" in str(exc.value)


async def test_create_pledge_need_not_found(pledge_service, mock_shelter_repo, mock_need_repo):
    shelter_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(id=str(shelter_id))
    mock_need_repo.get_by_id_for_update.return_value = None

    with pytest.raises(NeedNotFoundException) as exc:
        await pledge_service.create_pledge(shelter_id, uuid4(), uuid4(), valid_pledge_dto)
    assert "Need not found" in str(exc.value)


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


async def test_create_pledge_with_overflow(pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo):
    shelter_id = uuid4()
    need_id = uuid4()
    citizen_id = uuid4()

    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(id=str(shelter_id))
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
        quantity_needed=10,
        current_quantity=0,
        quantity_pledged=8,  # only 2 remaining
    )
    mock_pledge_repo.create.return_value = SimpleNamespace(
        id=str(uuid4()),
        citizen_id=str(citizen_id),
        need_id=str(need_id),
        quantity=2,
        overflow_quantity=3,
        status=PledgeStatus.ACTIVE,
        deadline=valid_pledge_dto.deadline,
    )

    dto = CreatePledgeRequestDTO(quantity=5, deadline=date.today() + timedelta(days=30))
    response = await pledge_service.create_pledge(shelter_id, need_id, citizen_id, dto)

    assert response.quantity == 2
    assert response.overflow_quantity == 3
    mock_need_repo.update.assert_awaited_once()


# ------------------------------
# review_overflow tests
# ------------------------------
@pytest.fixture
def review_dto():
    return ReviewOverflowRequestDTO(accepted_quantity=3)


async def test_review_overflow_success(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo, review_dto
):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    pledge_id = uuid4()

    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id)
    )
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
        quantity_needed=10,
        current_quantity=0,
        quantity_pledged=5,
    )
    mock_pledge_repo.get_by_id.return_value = SimpleNamespace(
        id=str(pledge_id),
        need_id=str(need_id),
        overflow_quantity=5,
        quantity=5,
    )
    mock_pledge_repo.update.return_value = SimpleNamespace(
        id=str(pledge_id),
        citizen_id=str(uuid4()),
        need_id=str(need_id),
        quantity=8,
        overflow_quantity=0,
        status=PledgeStatus.ACTIVE,
        deadline=date.today() + timedelta(days=30),
    )

    response = await pledge_service.review_overflow(shelter_id, need_id, pledge_id, manager_id, review_dto)

    assert isinstance(response, PledgeResponseDTO)
    assert response.overflow_quantity == 0
    mock_need_repo.update.assert_awaited_once()
    mock_pledge_repo.update.assert_awaited_once()


async def test_review_overflow_reject_all(
    pledge_service, mock_pledge_repo, mock_need_repo, mock_shelter_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    pledge_id = uuid4()

    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id)
    )
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
        quantity_needed=10,
        current_quantity=0,
        quantity_pledged=5,
    )
    mock_pledge_repo.get_by_id.return_value = SimpleNamespace(
        id=str(pledge_id),
        need_id=str(need_id),
        overflow_quantity=5,
        quantity=5,
    )
    mock_pledge_repo.update.return_value = SimpleNamespace(
        id=str(pledge_id),
        citizen_id=str(uuid4()),
        need_id=str(need_id),
        quantity=5,
        overflow_quantity=0,
        status=PledgeStatus.ACTIVE,
        deadline=date.today() + timedelta(days=30),
    )

    response = await pledge_service.review_overflow(
        shelter_id, need_id, pledge_id, manager_id,
        ReviewOverflowRequestDTO(accepted_quantity=0),
    )

    assert isinstance(response, PledgeResponseDTO)
    assert response.overflow_quantity == 0
    mock_need_repo.update.assert_not_awaited()


async def test_review_overflow_permission_denied(
    pledge_service, mock_shelter_repo, mock_need_repo, review_dto
):
    shelter_id = uuid4()
    need_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(uuid4())
    )
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
        quantity_needed=10,
        current_quantity=0,
        quantity_pledged=0,
    )

    with pytest.raises(PermissionDeniedException):
        await pledge_service.review_overflow(shelter_id, need_id, uuid4(), uuid4(), review_dto)


async def test_review_overflow_pledge_not_found(
    pledge_service, mock_pledge_repo, mock_shelter_repo, mock_need_repo, review_dto
):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id)
    )
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
        quantity_needed=10,
        current_quantity=0,
        quantity_pledged=0,
    )
    mock_pledge_repo.get_by_id.return_value = None

    with pytest.raises(PledgeNotFoundException):
        await pledge_service.review_overflow(shelter_id, need_id, uuid4(), manager_id, review_dto)


async def test_review_overflow_no_pending_overflow(
    pledge_service, mock_pledge_repo, mock_shelter_repo, mock_need_repo, review_dto
):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    pledge_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id)
    )
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
        quantity_needed=10,
        current_quantity=0,
        quantity_pledged=5,
    )
    mock_pledge_repo.get_by_id.return_value = SimpleNamespace(
        id=str(pledge_id),
        need_id=str(need_id),
        overflow_quantity=0,
    )

    with pytest.raises(PledgeOverflowAlreadyReviewedException):
        await pledge_service.review_overflow(shelter_id, need_id, pledge_id, manager_id, review_dto)


async def test_review_overflow_invalid_quantity(
    pledge_service, mock_pledge_repo, mock_shelter_repo, mock_need_repo
):
    manager_id = uuid4()
    shelter_id = uuid4()
    need_id = uuid4()
    pledge_id = uuid4()
    mock_shelter_repo.get_by_id.return_value = SimpleNamespace(
        id=str(shelter_id), manager_id=str(manager_id)
    )
    mock_need_repo.get_by_id_for_update.return_value = SimpleNamespace(
        id=str(need_id),
        shelter_id=str(shelter_id),
        quantity_needed=10,
        current_quantity=0,
        quantity_pledged=5,
    )
    mock_pledge_repo.get_by_id.return_value = SimpleNamespace(
        id=str(pledge_id),
        need_id=str(need_id),
        overflow_quantity=3,
    )

    with pytest.raises(InvalidOverflowQuantityException):
        await pledge_service.review_overflow(
            shelter_id, need_id, pledge_id, manager_id,
            ReviewOverflowRequestDTO(accepted_quantity=10),
        )
