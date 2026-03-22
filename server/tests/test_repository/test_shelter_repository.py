import pytest
import uuid
from unittest.mock import AsyncMock, MagicMock

from src.repositories.shelter_repository import ShelterRepository
from src.models.shelter_model import Shelter, ShelterStatus

pytestmark = pytest.mark.asyncio


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def repo():
    return ShelterRepository()


@pytest.fixture
def mock_session():
    session = AsyncMock()
    session.add = MagicMock()
    return session


def make_shelter(city: str = "Haifa", status: ShelterStatus = ShelterStatus.OPEN, wheelchair: bool = True) -> Shelter:
    return Shelter(
        id=uuid.uuid4(),
        name="Test Shelter",
        street="Main St",
        city=city,
        zip_code="12345",
        latitude=32.0,
        longitude=34.0,
        max_capacity=20,
        status=status,
        is_wheelchair_accessible=wheelchair,
        contact_phone="+1234567890",
        pet_friendly=False,
        opening_hours="9-5",
        manager_id=str(uuid.uuid4()),
    )


# ------------------------------
# get_all_shelters — no filters
# ------------------------------
async def test_get_all_shelters_no_filters(repo, mock_session):
    shelters = [make_shelter(), make_shelter()]
    result = MagicMock()
    result.scalars.return_value.all.return_value = shelters
    mock_session.execute.return_value = result
    mock_session.scalar.return_value = 2

    found, total = await repo.get_all_shelters(mock_session)

    assert found == shelters
    assert total == 2
    mock_session.execute.assert_awaited_once()


async def test_get_all_shelters_empty(repo, mock_session):
    result = MagicMock()
    result.scalars.return_value.all.return_value = []
    mock_session.execute.return_value = result
    mock_session.scalar.return_value = 0

    found, total = await repo.get_all_shelters(mock_session)

    assert found == []
    assert total == 0


# ------------------------------
# get_all_shelters — with filters
# ------------------------------
async def test_get_all_shelters_filter_by_city(repo, mock_session):
    shelter = make_shelter(city="TLV")
    result = MagicMock()
    result.scalars.return_value.all.return_value = [shelter]
    mock_session.execute.return_value = result
    mock_session.scalar.return_value = 1

    found, total = await repo.get_all_shelters(mock_session, city="TLV")

    assert len(found) == 1
    assert found[0].city == "TLV"
    mock_session.execute.assert_awaited_once()


async def test_get_all_shelters_filter_by_status(repo, mock_session):
    shelter = make_shelter(status=ShelterStatus.FULL)
    result = MagicMock()
    result.scalars.return_value.all.return_value = [shelter]
    mock_session.execute.return_value = result
    mock_session.scalar.return_value = 1

    found, total = await repo.get_all_shelters(mock_session, status=ShelterStatus.FULL)

    assert len(found) == 1
    assert found[0].status == ShelterStatus.FULL


async def test_get_all_shelters_filter_by_wheelchair(repo, mock_session):
    shelter = make_shelter(wheelchair=True)
    result = MagicMock()
    result.scalars.return_value.all.return_value = [shelter]
    mock_session.execute.return_value = result
    mock_session.scalar.return_value = 1

    found, total = await repo.get_all_shelters(mock_session, wheelchair=True)

    assert len(found) == 1
    assert found[0].is_wheelchair_accessible is True


async def test_get_all_shelters_all_filters_combined(repo, mock_session):
    shelter = make_shelter(city="Haifa", status=ShelterStatus.OPEN, wheelchair=False)
    result = MagicMock()
    result.scalars.return_value.all.return_value = [shelter]
    mock_session.execute.return_value = result
    mock_session.scalar.return_value = 1

    found, total = await repo.get_all_shelters(
        mock_session, city="Haifa", status=ShelterStatus.OPEN, wheelchair=False
    )

    assert len(found) == 1
    mock_session.execute.assert_awaited_once()


# ------------------------------
# get_shelter_by_id
# ------------------------------
async def test_get_shelter_by_id_found(repo, mock_session):
    shelter = make_shelter()
    result = MagicMock()
    result.scalar_one_or_none.return_value = shelter
    mock_session.execute.return_value = result

    found = await repo.get_by_id(mock_session, shelter.id)

    assert found is shelter
    mock_session.execute.assert_awaited_once()


async def test_get_shelter_by_id_not_found(repo, mock_session):
    result = MagicMock()
    result.scalar_one_or_none.return_value = None
    mock_session.execute.return_value = result

    found = await repo.get_by_id(mock_session, uuid.uuid4())

    assert found is None
