import pytest
import uuid
from unittest.mock import AsyncMock
from fastapi.testclient import TestClient

from src.app import app
from src.services.auth_service import get_auth_service
from src.dto.auth_dto import RegisterResponseDTO, LoginResponseDTO
from src.models.user_model import UserRole
from src.exceptions import (
    UserAlreadyExistsException,
    UserNotFoundException,
    UserBlockedException,
    InvalidRegistrationDataException,
)

# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_service():
    return AsyncMock()


@pytest.fixture
def client(mock_service):
    app.dependency_overrides[get_auth_service] = lambda: mock_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ------------------------------
# Shared dummy data
# ------------------------------
_user_id = uuid.uuid4()

_citizen_register_payload = {
    "full_name": "Test User",
    "phone_number": "+1234567890",
    "password": "password123",
    "role": "CITIZEN",
}

_manager_register_payload = {
    "full_name": "Manager User",
    "phone_number": "+1234567890",
    "password": "password123",
    "role": "MANAGER",
    "shelter": {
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
    },
}

_login_payload = {
    "phone_number": "+1234567890",
    "password": "password123",
}


def _make_register_response(role: UserRole = UserRole.CITIZEN) -> RegisterResponseDTO:
    return RegisterResponseDTO(
        id=_user_id,
        full_name="Test User",
        phone_number="+1234567890",
        role=role,
        no_show_count=0,
    )


def _make_login_response() -> LoginResponseDTO:
    return LoginResponseDTO(
        id=_user_id,
        full_name="Test User",
        phone_number="+1234567890",
        role=UserRole.CITIZEN,
        is_blocked=False,
        no_show_count=0,
        shelter_id=None,
    )


# ------------------------------
# POST /auth/register
# ------------------------------
def test_register_citizen_returns_201(client, mock_service):
    mock_service.register.return_value = _make_register_response()

    response = client.post("/auth/register", json=_citizen_register_payload)

    assert response.status_code == 201
    assert response.json()["full_name"] == "Test User"
    assert response.json()["role"] == "CITIZEN"


def test_register_manager_returns_201(client, mock_service):
    mock_service.register.return_value = _make_register_response(role=UserRole.MANAGER)

    response = client.post("/auth/register", json=_manager_register_payload)

    assert response.status_code == 201
    assert response.json()["role"] == "MANAGER"


def test_register_existing_user_returns_400(client, mock_service):
    mock_service.register.side_effect = UserAlreadyExistsException("User already exists")

    response = client.post("/auth/register", json=_citizen_register_payload)

    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_register_invalid_role_data_returns_400(client, mock_service):
    mock_service.register.side_effect = InvalidRegistrationDataException("Invalid data")

    response = client.post("/auth/register", json=_citizen_register_payload)

    assert response.status_code == 400
    assert "Invalid data" in response.json()["detail"]


# ------------------------------
# POST /auth/login
# ------------------------------
def test_login_success_returns_200_and_sets_cookie(client, mock_service):
    mock_service.login.return_value = (_make_login_response(), "fake.jwt.token")

    response = client.post("/auth/login", json=_login_payload)

    assert response.status_code == 200
    assert response.json()["full_name"] == "Test User"
    assert response.json()["shelter_id"] is None
    assert "access_token" in response.cookies


def test_login_invalid_credentials_returns_401(client, mock_service):
    mock_service.login.side_effect = UserNotFoundException("Invalid credentials")

    response = client.post("/auth/login", json=_login_payload)

    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["detail"]


def test_login_blocked_user_returns_401(client, mock_service):
    mock_service.login.side_effect = UserBlockedException("User is blocked")

    response = client.post("/auth/login", json=_login_payload)

    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["detail"]


# ------------------------------
# POST /auth/logout
# ------------------------------
def test_logout_returns_200_and_clears_cookie(client):
    response = client.post("/auth/logout")

    assert response.status_code == 200
    assert response.json() == {"success": True}
