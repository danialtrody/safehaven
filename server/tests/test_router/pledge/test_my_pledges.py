import uuid
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from src.app import app
from src.dto.pledge_dto import MyShelterPledgesListResponseDTO, PledgeResponseDTO
from src.exceptions import ShelterNotFoundException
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

_mock_citizen = User(
    id=str(_user_id), full_name="Citizen", phone_number="+1234567890",
    password_hash="hash", role=UserRole.CITIZEN,
)

_paginated_response = MyShelterPledgesListResponseDTO(
    pledges=[
        PledgeResponseDTO.model_validate({
            "id": uuid.uuid4(), "citizen_id": _user_id, "need_id": _need_id,
            "quantity": 5, "status": PledgeStatus.ACTIVE, "deadline": _future_date,
            "citizen": {"full_name": "Citizen", "phone_number": "+1234567890"},
            "need": {"title": "Blankets"},
        })
    ],
    page=1, limit=20, total=1,
)


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def client(mock_service):
    app.dependency_overrides[get_pledge_service] = lambda: mock_service
    app.dependency_overrides[_require_citizen] = lambda: _mock_citizen
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def client_no_auth(mock_service):
    app.dependency_overrides[get_pledge_service] = lambda: mock_service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ------------------------------
# GET /shelters/{shelter_id}/pledges/self
# ------------------------------
def test_get_my_pledges_for_shelter_success(client, mock_service):
    mock_service.get_my_pledges_for_shelter.return_value = _paginated_response

    response = client.get(f"/shelters/{_shelter_id}/pledges/self")

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert len(data["pledges"]) == 1
    mock_service.get_my_pledges_for_shelter.assert_awaited_once()


def test_get_my_pledges_for_shelter_shelter_not_found_returns_404(client, mock_service):
    mock_service.get_my_pledges_for_shelter.side_effect = ShelterNotFoundException()
    response = client.get(f"/shelters/{_shelter_id}/pledges/self")
    assert response.status_code == 404


def test_get_my_pledges_for_shelter_no_auth_returns_401(client_no_auth):
    response = client_no_auth.get(f"/shelters/{_shelter_id}/pledges/self")
    assert response.status_code == 401
