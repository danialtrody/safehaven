import uuid
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from src.app import app
from src.dto.pledge_dto import PledgeResponseDTO
from src.exceptions import (
    NeedNotFoundException,
    ShelterNotFoundException,
    PledgeNotFoundException,
    PledgeOverflowAlreadyReviewedException,
    InvalidOverflowQuantityException,
    PermissionDeniedException,
)
from src.models.pledge_model import PledgeStatus
from src.models.user_model import User, UserRole
from src.routers.pledge_router import _require_citizen, _require_manager
from src.services.pledge_service import get_pledge_service


# ------------------------------
# Shared dummy data
# ------------------------------
_user_id = uuid.uuid4()
_shelter_id = uuid.uuid4()
_need_id = uuid.uuid4()
_future_date = date.today() + timedelta(days=30)

_pledge_payload = {
    "quantity": 5,
    "deadline": str(_future_date),
}

_pledge_response = PledgeResponseDTO(
    id=uuid.uuid4(),
    citizen_id=_user_id,
    need_id=_need_id,
    quantity=5,
    overflow_quantity=0,
    status=PledgeStatus.ACTIVE,
    deadline=_future_date,
)

_mock_citizen = User(
    id=str(_user_id),
    full_name="Citizen",
    phone_number="+1234567890",
    password_hash="hash",
    role=UserRole.CITIZEN,
    no_show_count=0,
    is_blocked=False,
)

_manager_id = uuid.uuid4()
_pledge_id = uuid.uuid4()
_mock_manager = User(
    id=str(_manager_id),
    full_name="Manager",
    phone_number="+0987654321",
    password_hash="hash",
    role=UserRole.MANAGER,
    no_show_count=0,
    is_blocked=False,
)

_overflow_response = PledgeResponseDTO(
    id=_pledge_id,
    citizen_id=_user_id,
    need_id=_need_id,
    quantity=8,
    overflow_quantity=0,
    status=PledgeStatus.ACTIVE,
    deadline=_future_date,
)

_overflow_payload = {"accepted_quantity": 3}


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def client(mock_service):
    """Authenticated client with mocked pledge service."""
    app.dependency_overrides[get_pledge_service] = lambda: mock_service
    app.dependency_overrides[_require_citizen] = lambda: _mock_citizen
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def client_no_auth(mock_service):
    """Client with no authentication."""
    app.dependency_overrides[get_pledge_service] = lambda: mock_service
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture
def manager_client(mock_service):
    """Authenticated manager client with mocked pledge service."""
    app.dependency_overrides[get_pledge_service] = lambda: mock_service
    app.dependency_overrides[_require_manager] = lambda: _mock_manager
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


# ------------------------------
# POST /shelters/{shelter_id}/needs/{need_id}/pledges
# ------------------------------
def test_create_pledge_success(client, mock_service):
    mock_service.create_pledge.return_value = _pledge_response

    response = client.post(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges",
        json=_pledge_payload,
    )

    assert response.status_code == 201
    assert response.json()["quantity"] == 5
    assert response.json()["status"] == "ACTIVE"
    assert response.json()["deadline"] == str(_future_date)
    mock_service.create_pledge.assert_awaited_once()


def test_create_pledge_shelter_not_found_returns_404(client, mock_service):
    mock_service.create_pledge.side_effect = ShelterNotFoundException("Shelter not found.")

    response = client.post(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges",
        json=_pledge_payload,
    )

    assert response.status_code == 404
    assert "Shelter not found" in response.json()["detail"]


def test_create_pledge_need_not_found_returns_404(client, mock_service):
    mock_service.create_pledge.side_effect = NeedNotFoundException("Need not found.")

    response = client.post(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges",
        json=_pledge_payload,
    )

    assert response.status_code == 404
    assert "Need not found" in response.json()["detail"]


def test_create_pledge_no_auth_returns_401(client_no_auth):
    response = client_no_auth.post(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges",
        json=_pledge_payload,
    )

    assert response.status_code == 401


# ------------------------------
# PATCH /shelters/{shelter_id}/needs/{need_id}/pledges/{pledge_id}/overflow
# ------------------------------
def test_review_overflow_success(manager_client, mock_service):
    mock_service.review_overflow.return_value = _overflow_response

    response = manager_client.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges/{_pledge_id}/overflow",
        json=_overflow_payload,
    )

    assert response.status_code == 200
    assert response.json()["overflow_quantity"] == 0
    assert response.json()["quantity"] == 8
    mock_service.review_overflow.assert_awaited_once()


def test_review_overflow_shelter_not_found_returns_404(manager_client, mock_service):
    mock_service.review_overflow.side_effect = ShelterNotFoundException("Shelter not found.")

    response = manager_client.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges/{_pledge_id}/overflow",
        json=_overflow_payload,
    )

    assert response.status_code == 404


def test_review_overflow_need_not_found_returns_404(manager_client, mock_service):
    mock_service.review_overflow.side_effect = NeedNotFoundException("Need not found.")

    response = manager_client.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges/{_pledge_id}/overflow",
        json=_overflow_payload,
    )

    assert response.status_code == 404


def test_review_overflow_pledge_not_found_returns_404(manager_client, mock_service):
    mock_service.review_overflow.side_effect = PledgeNotFoundException("Pledge not found.")

    response = manager_client.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges/{_pledge_id}/overflow",
        json=_overflow_payload,
    )

    assert response.status_code == 404


def test_review_overflow_permission_denied_returns_403(manager_client, mock_service):
    mock_service.review_overflow.side_effect = PermissionDeniedException("You do not own this shelter.")

    response = manager_client.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges/{_pledge_id}/overflow",
        json=_overflow_payload,
    )

    assert response.status_code == 403


def test_review_overflow_already_reviewed_returns_409(manager_client, mock_service):
    mock_service.review_overflow.side_effect = PledgeOverflowAlreadyReviewedException("No pending overflow.")

    response = manager_client.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges/{_pledge_id}/overflow",
        json=_overflow_payload,
    )

    assert response.status_code == 409


def test_review_overflow_invalid_quantity_returns_422(manager_client, mock_service):
    mock_service.review_overflow.side_effect = InvalidOverflowQuantityException("accepted_quantity exceeds overflow_quantity.")

    response = manager_client.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges/{_pledge_id}/overflow",
        json=_overflow_payload,
    )

    assert response.status_code == 422


def test_review_overflow_no_auth_returns_401(client_no_auth):
    response = client_no_auth.patch(
        f"/shelters/{_shelter_id}/needs/{_need_id}/pledges/{_pledge_id}/overflow",
        json=_overflow_payload,
    )

    assert response.status_code == 401
