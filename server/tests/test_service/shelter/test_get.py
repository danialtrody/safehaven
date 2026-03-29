from uuid import uuid4
from unittest.mock import ANY, AsyncMock

import pytest

from src.services.shelter_service import ShelterService
from src.models.shelter_model import Shelter, ShelterStatus
from src.dto.shelter_dto import (
    AddressDTO,
    PledgedSheltersListResponseDTO,
    ShelterResponseDTO,
)
from src.exceptions import ShelterNotFoundException


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_repo():
    return AsyncMock()


@pytest.fixture
def shelter_service(mock_repo):
    return ShelterService(repo=mock_repo)


def _make_shelter(shelter_id, manager_id=None):
    return Shelter(
        id=shelter_id, name="Shelter A", street="Main St", city="Haifa",
        zip_code="12345", latitude=32.0, longitude=34.0, max_capacity=10,
        status="OPEN", is_wheelchair_accessible=True, contact_phone="+1234567890",
        pet_friendly=False, opening_hours="9-5", manager_id=str(manager_id or uuid4()),
    )


# ------------------------------
# get_shelters
# ------------------------------
async def test_get_shelters_returns_list(shelter_service, mock_repo):
    shelter_id = uuid4()
    mock_repo.get_all_shelters.return_value = ([_make_shelter(shelter_id)], 1)

    result = await shelter_service.get_shelters()

    assert len(result.shelters) == 1
    assert result.shelters[0].name == "Shelter A"
    mock_repo.get_all_shelters.assert_awaited_once()


async def test_get_shelters_empty(shelter_service, mock_repo):
    mock_repo.get_all_shelters.return_value = ([], 0)

    result = await shelter_service.get_shelters()

    assert result.shelters == []


async def test_get_shelters_passes_filters(shelter_service, mock_repo):
    mock_repo.get_all_shelters.return_value = ([], 0)

    await shelter_service.get_shelters(city="TLV", status="OPEN", wheelchair=True)

    mock_repo.get_all_shelters.assert_awaited_once_with(
        ANY, city="TLV", status="OPEN", wheelchair=True, page=1, limit=20,
    )


async def test_get_shelters_where_citizen_has_pledges(shelter_service, mock_repo):
    citizen_id = uuid4()
    shelter_id = uuid4()
    mock_repo.get_shelters_where_citizen_has_pledges.return_value = (
        [(_make_shelter(shelter_id), True)],
        1,
    )

    result = await shelter_service.get_shelters_where_citizen_has_pledges(citizen_id)

    assert isinstance(result, PledgedSheltersListResponseDTO)
    assert len(result.shelters) == 1
    assert result.shelters[0].is_blocked is True
    assert result.total == 1
    mock_repo.get_shelters_where_citizen_has_pledges.assert_awaited_once_with(
        ANY, citizen_id, page=1, limit=20,
    )


# ------------------------------
# get_shelter_by_id
# ------------------------------
async def test_get_shelter_by_id_success(shelter_service, mock_repo):
    shelter_id = uuid4()
    mock_repo.get_by_id.return_value = Shelter(
        id=shelter_id, name="Found Shelter", street="Side St", city="Jerusalem",
        zip_code="91000", latitude=31.7, longitude=35.2, max_capacity=50,
        status="OPEN", is_wheelchair_accessible=False, contact_phone="+9720501234567",
        pet_friendly=True, opening_hours="24/7", manager_id=str(uuid4()),
    )

    result = await shelter_service.get_shelter_by_id(shelter_id)

    assert isinstance(result, ShelterResponseDTO)
    assert result.name == "Found Shelter"


async def test_get_shelter_by_id_not_found(shelter_service, mock_repo):
    mock_repo.get_by_id.return_value = None

    with pytest.raises(ShelterNotFoundException):
        await shelter_service.get_shelter_by_id(uuid4())
