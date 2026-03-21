import pytest
import uuid
from unittest.mock import AsyncMock
from fastapi.testclient import TestClient

from src.app import app
from src.services.category_service import get_category_service
from src.routers.category_router import _require_manager
from src.models.user_model import User, UserRole
from src.dto.category_dto import CategoryResponseDTO
from src.exceptions import CategoryAlreadyExistsException


# ------------------------------
# Shared dummy data
# ------------------------------
_user_id = uuid.uuid4()
_category_id = uuid.uuid4()

_category_payload = {
    "name": "FOOD",
}

_category_response = CategoryResponseDTO(
    id=_category_id,
    name="FOOD",
)

_mock_manager = User(
    id=str(_user_id),
    full_name="Manager",
    phone_number="+1234567890",
    password_hash="hash",
    role=UserRole.MANAGER,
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
    """Authenticated client with mocked category service."""
    app.dependency_overrides[get_category_service] = lambda: mock_service
    app.dependency_overrides[_require_manager] = lambda: _mock_manager
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_no_auth(mock_service):
    """Client with no authentication."""
    app.dependency_overrides[get_category_service] = lambda: mock_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ------------------------------
# POST /categories
# ------------------------------
def test_create_category_success(client, mock_service):
    mock_service.create_category.return_value = _category_response

    response = client.post("/categories", json=_category_payload)

    assert response.status_code == 201
    assert response.json()["name"] == "FOOD"
    mock_service.create_category.assert_awaited_once()


def test_create_category_already_exists_returns_400(client, mock_service):
    mock_service.create_category.side_effect = CategoryAlreadyExistsException(
        "Category already exists."
    )

    response = client.post("/categories", json=_category_payload)

    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_create_category_no_auth_returns_401(client_no_auth):
    response = client_no_auth.post("/categories", json=_category_payload)

    assert response.status_code == 401
