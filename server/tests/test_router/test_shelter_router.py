import pytest
import uuid
from unittest.mock import AsyncMock
from fastapi.testclient import TestClient

from src.app import app
from src.services.shelter_service import get_shelter_service
from src.dependencies.auth import get_current_user
from src.dto.shelter_dto import ShelterResponseDTO
from src.models.shelter_model import ShelterStatus
from src.exceptions import PermissionDeniedException

# ------------------------------
# Shared dummy data
# ------------------------------
_user_id = uuid.uuid4()
_shelter_id = uuid.uuid4()

_shelter_payload = {
    "name": "Test Shelter",
    "address": {"street": "Main St", "city": "Haifa", "zip_code": "12345"},
    "latitude": 32.0,
    "longitude": 34.0,
    "max_capacity": 20,
    "status": "OPEN",
    "is_wheelchair_accessible": True,
    "contact_phone": "+1234567890",
    "pet_friendly": False,
    "opening_hours": "8-20",
}

_shelter_response = ShelterResponseDTO(
    id=_shelter_id,
    name="Test Shelter",
    address={"street": "Main St", "city": "Haifa", "zip_code": "12345"},
    latitude=32.0,
    longitude=34.0,
    max_capacity=20,
    status=ShelterStatus.OPEN,
    is_wheelchair_accessible=True,
    contact_phone="+1234567890",
    pet_friendly=False,
    opening_hours="8-20",
)


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_service():
    return AsyncMock()


@pytest.fixture
def client(mock_service):
    """Authenticated client with mocked shelter service."""
    app.dependency_overrides[get_shelter_service] = lambda: mock_service
    app.dependency_overrides[get_current_user] = lambda: _user_id
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_no_auth(mock_service):
    """Client with no authentication."""
    app.dependency_overrides[get_shelter_service] = lambda: mock_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ------------------------------
# POST /shelters
# ------------------------------
def test_create_shelter_success(client, mock_service):
    mock_service.create_shelter.return_value = _shelter_response

    response = client.post("/shelters", json=_shelter_payload)

    assert response.status_code == 201
    assert response.json()["name"] == "Test Shelter"
    assert response.json()["status"] == "OPEN"
    mock_service.create_shelter.assert_awaited_once()


def test_create_shelter_permission_denied_returns_403(client, mock_service):
    mock_service.create_shelter.side_effect = PermissionDeniedException(
        "Only managers can create shelters."
    )

    response = client.post("/shelters", json=_shelter_payload)

    assert response.status_code == 403
    assert "managers" in response.json()["detail"]


def test_create_shelter_no_auth_returns_401(client_no_auth):
    response = client_no_auth.post("/shelters", json=_shelter_payload)

    assert response.status_code == 401
