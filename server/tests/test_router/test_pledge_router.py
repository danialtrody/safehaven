import uuid
from datetime import date, timedelta
from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from src.app import app
from src.dto.pledge_dto import PledgeResponseDTO
from src.exceptions import NeedNotFoundException, ShelterNotFoundException
from src.models.pledge_model import PledgeStatus
from src.models.user_model import User, UserRole
from src.routers.pledge_router import _require_citizen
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


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_service():
    return AsyncMock()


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
