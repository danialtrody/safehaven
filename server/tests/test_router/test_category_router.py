import pytest
import uuid
from unittest.mock import AsyncMock
from fastapi.testclient import TestClient

from src.app import app
from src.services.category_service import get_category_service
from src.dependencies.auth import extract_user_id_from_jwt
from src.routers.category_router import _require_manager
from src.models.user_model import User, UserRole
from src.dto.category_dto import CategoryResponseDTO, CategoriesListResponseDTO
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

_categories_list_response = CategoriesListResponseDTO(
    categories=[_category_response],
    page=1,
    limit=20,
    total=1,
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
def client_get(mock_service):
    """Authenticated GET /categories."""
    app.dependency_overrides[get_category_service] = lambda: mock_service
    app.dependency_overrides[extract_user_id_from_jwt] = lambda: _user_id
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_manager(mock_service):
    """Manager for POST /categories."""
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
# GET /categories
# ------------------------------
def test_get_categories_success(client_get, mock_service):
    mock_service.get_categories.return_value = _categories_list_response

    response = client_get.get("/categories")

    assert response.status_code == 200
    data = response.json()
    assert len(data["categories"]) == 1
    assert data["categories"][0]["name"] == "FOOD"
    assert data["page"] == 1
    assert data["limit"] == 20
    assert data["total"] == 1
    mock_service.get_categories.assert_awaited_once_with(page=1, limit=20)


def test_get_categories_with_pagination(client_get, mock_service):
    mock_service.get_categories.return_value = CategoriesListResponseDTO(
        categories=[], page=2, limit=10, total=0
    )

    response = client_get.get("/categories?page=2&limit=10")

    assert response.status_code == 200
    mock_service.get_categories.assert_awaited_once_with(page=2, limit=10)


def test_get_categories_no_auth_returns_401(client_no_auth, mock_service):
    mock_service.get_categories.return_value = CategoriesListResponseDTO(
        categories=[], page=1, limit=20, total=0
    )

    response = client_no_auth.get("/categories")

    assert response.status_code == 401


# ------------------------------
# POST /categories
# ------------------------------
def test_create_category_success(client_manager, mock_service):
    mock_service.create_category.return_value = _category_response

    response = client_manager.post("/categories", json=_category_payload)

    assert response.status_code == 201
    assert response.json()["name"] == "FOOD"
    mock_service.create_category.assert_awaited_once()


def test_create_category_already_exists_returns_400(client_manager, mock_service):
    mock_service.create_category.side_effect = CategoryAlreadyExistsException(
        "Category already exists."
    )

    response = client_manager.post("/categories", json=_category_payload)

    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_create_category_no_auth_returns_401(client_no_auth):
    response = client_no_auth.post("/categories", json=_category_payload)

    assert response.status_code == 401
