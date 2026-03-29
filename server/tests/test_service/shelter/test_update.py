from uuid import uuid4
from unittest.mock import ANY, AsyncMock

import pytest

from src.services.shelter_service import ShelterService
from src.models.shelter_model import Shelter
from src.dto.shelter_dto import ShelterResponseDTO, UpdateAddressDTO, UpdateShelterRequestDTO
from src.exceptions import PermissionDeniedException, ShelterNotFoundException


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def mock_repo():
    return AsyncMock()


@pytest.fixture
def shelter_service(mock_repo):
    return ShelterService(repo=mock_repo)


def _make_shelter(shelter_id, manager_id, name="Shelter"):
    return Shelter(
        id=shelter_id, name=name, street="Main St", city="Haifa",
        zip_code="12345", latitude=0.0, longitude=0.0, max_capacity=10,
        status="OPEN", is_wheelchair_accessible=False, contact_phone="+1234567890",
        pet_friendly=False, opening_hours="9-5", manager_id=str(manager_id),
    )


# ------------------------------
# Tests
# ------------------------------
async def test_update_shelter_success(shelter_service, mock_repo):
    shelter_id, manager_id = uuid4(), uuid4()
    mock_repo.get_by_id.return_value = _make_shelter(shelter_id, manager_id, "Old Name")
    mock_repo.update.return_value = _make_shelter(shelter_id, manager_id, "New Name")

    result = await shelter_service.update_shelter(
        shelter_id, UpdateShelterRequestDTO(name="New Name"), manager_id
    )

    assert isinstance(result, ShelterResponseDTO)
    assert result.name == "New Name"
    mock_repo.update.assert_awaited_once_with(ANY, shelter_id, {"name": "New Name"})


async def test_update_shelter_not_found(shelter_service, mock_repo):
    mock_repo.get_by_id.return_value = None

    with pytest.raises(ShelterNotFoundException):
        await shelter_service.update_shelter(
            uuid4(), UpdateShelterRequestDTO(status="OPEN"), uuid4()
        )


async def test_update_shelter_address_flattened(shelter_service, mock_repo):
    shelter_id, manager_id = uuid4(), uuid4()
    mock_repo.get_by_id.return_value = _make_shelter(shelter_id, manager_id)
    mock_repo.update.return_value = Shelter(
        id=shelter_id, name="Shelter", street="New St", city="New City",
        zip_code="12345", latitude=0.0, longitude=0.0, max_capacity=10,
        status="OPEN", is_wheelchair_accessible=False, contact_phone="+1234567890",
        pet_friendly=False, manager_id=str(manager_id),
    )

    dto = UpdateShelterRequestDTO(address=UpdateAddressDTO(street="New St", city="New City"))
    await shelter_service.update_shelter(shelter_id, dto, manager_id)

    mock_repo.update.assert_awaited_once_with(
        ANY, shelter_id, {"street": "New St", "city": "New City"}
    )


async def test_update_shelter_empty_body_returns_unchanged(shelter_service, mock_repo):
    shelter_id, manager_id = uuid4(), uuid4()
    mock_repo.get_by_id.return_value = _make_shelter(shelter_id, manager_id, "Unchanged")

    result = await shelter_service.update_shelter(
        shelter_id, UpdateShelterRequestDTO(), manager_id
    )

    mock_repo.update.assert_not_awaited()
    assert result.name == "Unchanged"


async def test_update_shelter_wrong_manager_raises_permission_denied(shelter_service, mock_repo):
    shelter_id, manager_id, different_manager_id = uuid4(), uuid4(), uuid4()
    mock_repo.get_by_id.return_value = _make_shelter(shelter_id, different_manager_id)

    with pytest.raises(PermissionDeniedException):
        await shelter_service.update_shelter(
            shelter_id, UpdateShelterRequestDTO(name="Hack"), manager_id
        )
