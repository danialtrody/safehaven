import pytest
import uuid
from fastapi.testclient import TestClient

from src.app import app
from src.services.shelter_service import get_shelter_service
from src.dependencies.auth import get_authenticated_user_by_jwt
from src.routers.shelter_router import _require_citizen, _require_manager
from src.models.user_model import User, UserRole
from src.dto.shelter_dto import (
    PledgedShelterResponseDTO,
    PledgedSheltersListResponseDTO,
    ShelterResponseDTO,
    SheltersListResponseDTO,
)
from src.models.shelter_model import ShelterStatus
from src.exceptions import PermissionDeniedException, ShelterNotFoundException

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
_mock_manager = User(
    id=str(_user_id),
    full_name="Manager",
    phone_number="+1234567890",
    password_hash="hash",
    role=UserRole.MANAGER,
)

_citizen_id = uuid.uuid4()
_mock_citizen = User(
    id=str(_citizen_id),
    full_name="Citizen",
    phone_number="+9876543210",
    password_hash="hash",
    role=UserRole.CITIZEN,
)


@pytest.fixture
def client(mock_service):
    """Authenticated client with mocked shelter service."""
    app.dependency_overrides[get_shelter_service] = lambda: mock_service
    app.dependency_overrides[_require_manager] = lambda: _mock_manager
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


@pytest.fixture
def client_citizen(mock_service):
    app.dependency_overrides[get_shelter_service] = lambda: mock_service
    app.dependency_overrides[_require_citizen] = lambda: _mock_citizen
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_manager_jwt(mock_service):
    """JWT user is manager — citizen-only routes return 403."""
    app.dependency_overrides[get_shelter_service] = lambda: mock_service
    app.dependency_overrides[get_authenticated_user_by_jwt] = lambda: _mock_manager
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



def test_create_shelter_no_auth_returns_401(client_no_auth):
    response = client_no_auth.post("/shelters", json=_shelter_payload)

    assert response.status_code == 401


# ------------------------------
# GET /shelters
# ------------------------------
def test_get_shelters_success(client, mock_service):
    mock_service.get_shelters.return_value = SheltersListResponseDTO(
        shelters=[_shelter_response], page=1, limit=20, total=1
    )

    response = client.get("/shelters")

    assert response.status_code == 200
    data = response.json()
    assert "shelters" in data
    assert len(data["shelters"]) == 1
    assert data["shelters"][0]["name"] == "Test Shelter"
    mock_service.get_shelters.assert_awaited_once()


def test_get_shelters_empty(client, mock_service):
    mock_service.get_shelters.return_value = SheltersListResponseDTO(shelters=[], page=1, limit=20, total=0)

    response = client.get("/shelters")

    assert response.status_code == 200
    assert response.json()["shelters"] == []


def test_get_shelters_with_filters(client, mock_service):
    mock_service.get_shelters.return_value = SheltersListResponseDTO(
        shelters=[_shelter_response], page=1, limit=20, total=1
    )

    response = client.get("/shelters?city=Haifa&status=OPEN&wheelchair=true")

    assert response.status_code == 200
    mock_service.get_shelters.assert_awaited_once_with(
        city="Haifa", status=ShelterStatus.OPEN, wheelchair=True, page=1, limit=20
    )


# ------------------------------
# GET /shelters/self/pledged-shelters — CITIZEN
# ------------------------------
def test_get_pledged_shelters_success(client_citizen, mock_service):
    pledged_shelter_response = PledgedShelterResponseDTO.model_validate(
        {**_shelter_response.model_dump(), "is_blocked": True}
    )
    mock_service.get_shelters_where_citizen_has_pledges.return_value = PledgedSheltersListResponseDTO(
        shelters=[pledged_shelter_response], page=1, limit=20, total=1
    )

    response = client_citizen.get("/shelters/self/pledged-shelters")

    assert response.status_code == 200
    data = response.json()
    assert len(data["shelters"]) == 1
    assert data["shelters"][0]["name"] == "Test Shelter"
    assert data["shelters"][0]["is_blocked"] is True
    assert data["total"] == 1
    mock_service.get_shelters_where_citizen_has_pledges.assert_awaited_once_with(
        _citizen_id, page=1, limit=20
    )


def test_get_pledged_shelters_no_auth_returns_401(client_no_auth):
    response = client_no_auth.get("/shelters/self/pledged-shelters")

    assert response.status_code == 401


def test_get_pledged_shelters_manager_returns_403(client_manager_jwt):
    response = client_manager_jwt.get("/shelters/self/pledged-shelters")

    assert response.status_code == 403


# ------------------------------
# GET /shelters/{id}
# ------------------------------
def test_get_shelter_by_id_success(client, mock_service):
    mock_service.get_shelter_by_id.return_value = _shelter_response

    response = client.get(f"/shelters/{_shelter_id}")

    assert response.status_code == 200
    assert response.json()["id"] == str(_shelter_id)
    assert response.json()["name"] == "Test Shelter"
    mock_service.get_shelter_by_id.assert_awaited_once_with(_shelter_id)


def test_get_shelters_no_auth_returns_200(client_no_auth, mock_service):
    mock_service.get_shelters.return_value = SheltersListResponseDTO(shelters=[], page=1, limit=20, total=0)

    response = client_no_auth.get("/shelters")

    assert response.status_code == 200


def test_get_shelter_by_id_not_found_returns_404(client, mock_service):
    mock_service.get_shelter_by_id.side_effect = ShelterNotFoundException(
        "Shelter not found."
    )

    response = client.get(f"/shelters/{_shelter_id}")

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


# ------------------------------
# PATCH /shelters/{id}
# ------------------------------
_update_payload = {"name": "Updated Shelter", "status": "CLOSED"}

_updated_response = ShelterResponseDTO(
    id=_shelter_id,
    name="Updated Shelter",
    address={"street": "Main St", "city": "Haifa", "zip_code": "12345"},
    latitude=32.0,
    longitude=34.0,
    max_capacity=20,
    status=ShelterStatus.CLOSED,
    is_wheelchair_accessible=True,
    contact_phone="+1234567890",
    pet_friendly=False,
    opening_hours="8-20",
)


def test_update_shelter_success(client, mock_service):
    mock_service.update_shelter.return_value = _updated_response

    response = client.patch(f"/shelters/{_shelter_id}", json=_update_payload)

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Shelter"
    assert response.json()["status"] == "CLOSED"
    mock_service.update_shelter.assert_awaited_once()


def test_update_shelter_not_found_returns_404(client, mock_service):
    mock_service.update_shelter.side_effect = ShelterNotFoundException("Shelter not found.")

    response = client.patch(f"/shelters/{_shelter_id}", json=_update_payload)

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_update_shelter_permission_denied_returns_403(client, mock_service):
    mock_service.update_shelter.side_effect = PermissionDeniedException(
        "Only managers can update shelters."
    )

    response = client.patch(f"/shelters/{_shelter_id}", json=_update_payload)

    assert response.status_code == 403
    assert "managers" in response.json()["detail"]


def test_update_shelter_no_auth_returns_401(client_no_auth):
    response = client_no_auth.patch(f"/shelters/{_shelter_id}", json=_update_payload)

    assert response.status_code == 401
