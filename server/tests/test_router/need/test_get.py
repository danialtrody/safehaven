import uuid

import pytest
from fastapi.testclient import TestClient

from src.app import app
from src.dependencies.auth import get_authenticated_user_by_jwt
from src.dto.need_dto import NeedResponseDTO, NeedsListResponseDTO
from src.exceptions import ShelterNotFoundException
from src.models.need_model import NeedPriority
from src.models.user_model import User, UserRole
from src.services.need_service import get_need_service


# ------------------------------
# Shared dummy data
# ------------------------------
_user_id = uuid.uuid4()
_shelter_id = uuid.uuid4()
_need_id = uuid.uuid4()

_need_response = NeedResponseDTO(
    id=_need_id, title="Water bottles",
    description="Bottled water for shelter residents",
    category_id=uuid.uuid4(), quantity_needed=50,
    quantity_pledged=0, current_quantity=0, priority="NORMAL",
)

_needs_list_response = NeedsListResponseDTO(
    needs=[_need_response],
    categories=[{"id": str(_need_response.category_id), "name": "WATER"}],
    page=1, limit=20, total=1,
)

_mock_citizen = User(
    id=str(uuid.uuid4()), full_name="Citizen", phone_number="+1111111111",
    password_hash="hash", role=UserRole.CITIZEN,
)


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def client_auth(mock_service):
    app.dependency_overrides[get_need_service] = lambda: mock_service
    app.dependency_overrides[get_authenticated_user_by_jwt] = lambda: _mock_citizen
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_no_auth(mock_service):
    app.dependency_overrides[get_need_service] = lambda: mock_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ------------------------------
# GET /shelters/{shelter_id}/needs
# ------------------------------
def test_get_shelter_needs_success(client_auth, mock_service):
    mock_service.get_shelter_needs.return_value = _needs_list_response

    response = client_auth.get(f"/shelters/{_shelter_id}/needs")

    assert response.status_code == 200
    data = response.json()
    assert len(data["needs"]) == 1
    assert data["needs"][0]["title"] == "Water bottles"
    assert data["categories"][0]["name"] == "WATER"
    mock_service.get_shelter_needs.assert_awaited_once_with(
        _shelter_id, category_ids=None, priority=None, page=1, limit=20,
        current_user_id=uuid.UUID(_mock_citizen.id), current_user_role=UserRole.CITIZEN,
    )


def test_get_shelter_needs_with_filters(client_auth, mock_service):
    mock_service.get_shelter_needs.return_value = NeedsListResponseDTO(
        needs=[], categories=[], page=2, limit=10, total=0
    )
    cat_id = uuid.uuid4()
    response = client_auth.get(
        f"/shelters/{_shelter_id}/needs?page=2&limit=10&category_id={cat_id}&priority=HIGH"
    )

    assert response.status_code == 200
    mock_service.get_shelter_needs.assert_awaited_once_with(
        _shelter_id, category_ids=[cat_id], priority=NeedPriority.HIGH, page=2, limit=10,
        current_user_id=uuid.UUID(_mock_citizen.id), current_user_role=UserRole.CITIZEN,
    )


def test_get_shelter_needs_multiple_category_ids(client_auth, mock_service):
    mock_service.get_shelter_needs.return_value = NeedsListResponseDTO(
        needs=[], categories=[], page=1, limit=20, total=0
    )
    cat1, cat2 = uuid.uuid4(), uuid.uuid4()
    response = client_auth.get(
        f"/shelters/{_shelter_id}/needs?category_id={cat1}&category_id={cat2}"
    )

    assert response.status_code == 200
    mock_service.get_shelter_needs.assert_awaited_once_with(
        _shelter_id, category_ids=[cat1, cat2], priority=None, page=1, limit=20,
        current_user_id=uuid.UUID(_mock_citizen.id), current_user_role=UserRole.CITIZEN,
    )


def test_get_shelter_needs_not_found_returns_404(client_auth, mock_service):
    mock_service.get_shelter_needs.side_effect = ShelterNotFoundException("Shelter with id not found.")
    response = client_auth.get(f"/shelters/{_shelter_id}/needs")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


def test_get_shelter_needs_no_auth_returns_401(client_no_auth):
    response = client_no_auth.get(f"/shelters/{_shelter_id}/needs")
    assert response.status_code == 401
