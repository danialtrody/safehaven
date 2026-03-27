import pytest
import uuid
from unittest.mock import MagicMock

from src.repositories.shelter_repository import ShelterRepository
from src.models.shelter_model import Shelter, ShelterStatus

pytestmark = pytest.mark.asyncio


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def repo():
    return ShelterRepository()


def _exec_count_result(total: int) -> MagicMock:
    r = MagicMock()
    r.scalar_one.return_value = total
    return r


def _exec_list_result(items: list) -> MagicMock:
    r = MagicMock()
    r.scalars.return_value.all.return_value = items
    return r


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
    mock_session.execute.side_effect = [
        _exec_count_result(2),
        _exec_list_result(shelters),
    ]

    found, total = await repo.get_all_shelters(mock_session)

    assert found == shelters
    assert total == 2
    assert mock_session.execute.await_count == 2


async def test_get_all_shelters_empty(repo, mock_session):
    mock_session.execute.side_effect = [
        _exec_count_result(0),
        _exec_list_result([]),
    ]

    found, total = await repo.get_all_shelters(mock_session)

    assert found == []
    assert total == 0


# ------------------------------
# get_all_shelters — with filters
# ------------------------------
async def test_get_all_shelters_filter_by_city(repo, mock_session):
    shelter = make_shelter(city="TLV")
    mock_session.execute.side_effect = [
        _exec_count_result(1),
        _exec_list_result([shelter]),
    ]

    found, total = await repo.get_all_shelters(mock_session, city="TLV")

    assert len(found) == 1
    assert found[0].city == "TLV"
    assert mock_session.execute.await_count == 2


async def test_get_all_shelters_filter_by_status(repo, mock_session):
    shelter = make_shelter(status=ShelterStatus.FULL)
    mock_session.execute.side_effect = [
        _exec_count_result(1),
        _exec_list_result([shelter]),
    ]

    found, total = await repo.get_all_shelters(mock_session, status=ShelterStatus.FULL)

    assert len(found) == 1
    assert found[0].status == ShelterStatus.FULL


async def test_get_all_shelters_filter_by_wheelchair(repo, mock_session):
    shelter = make_shelter(wheelchair=True)
    mock_session.execute.side_effect = [
        _exec_count_result(1),
        _exec_list_result([shelter]),
    ]

    found, total = await repo.get_all_shelters(mock_session, wheelchair=True)

    assert len(found) == 1
    assert found[0].is_wheelchair_accessible is True


async def test_get_all_shelters_all_filters_combined(repo, mock_session):
    shelter = make_shelter(city="Haifa", status=ShelterStatus.OPEN, wheelchair=False)
    mock_session.execute.side_effect = [
        _exec_count_result(1),
        _exec_list_result([shelter]),
    ]

    found, total = await repo.get_all_shelters(
        mock_session, city="Haifa", status=ShelterStatus.OPEN, wheelchair=False
    )

    assert len(found) == 1
    assert mock_session.execute.await_count == 2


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


# ------------------------------
# get_by_manager_id
# ------------------------------
async def test_get_by_manager_id_found(repo, mock_session):
    shelter = make_shelter()
    result = MagicMock()
    result.scalar_one_or_none.return_value = shelter
    mock_session.execute.return_value = result

    found = await repo.get_by_manager_id(mock_session, str(shelter.manager_id))

    assert found is shelter
    mock_session.execute.assert_awaited_once()


async def test_get_by_manager_id_not_found(repo, mock_session):
    result = MagicMock()
    result.scalar_one_or_none.return_value = None
    mock_session.execute.return_value = result

    found = await repo.get_by_manager_id(mock_session, str(uuid.uuid4()))

    assert found is None


# ------------------------------
# get_shelters_where_citizen_has_pledges
# ------------------------------
async def test_get_shelters_where_citizen_has_pledges_returns_rows(repo, mock_session):
    citizen_id = uuid.uuid4()
    shelter = make_shelter()
    # First execute: count subquery; second execute: main SELECT with JOIN
    count_result = MagicMock()
    count_result.scalar_one.return_value = 1
    list_result = MagicMock()
    list_result.all.return_value = [(shelter, False)]
    mock_session.execute.side_effect = [count_result, list_result]

    rows, total = await repo.get_shelters_where_citizen_has_pledges(mock_session, citizen_id)

    assert total == 1
    assert len(rows) == 1
    assert rows[0] == (shelter, False)
    assert mock_session.execute.await_count == 2


async def test_get_shelters_where_citizen_has_pledges_blocked_flag(repo, mock_session):
    citizen_id = uuid.uuid4()
    shelter = make_shelter()
    count_result = MagicMock()
    count_result.scalar_one.return_value = 1
    list_result = MagicMock()
    list_result.all.return_value = [(shelter, True)]  # citizen is blocked at this shelter
    mock_session.execute.side_effect = [count_result, list_result]

    rows, total = await repo.get_shelters_where_citizen_has_pledges(mock_session, citizen_id)

    assert rows[0] == (shelter, True)


async def test_get_shelters_where_citizen_has_pledges_empty(repo, mock_session):
    count_result = MagicMock()
    count_result.scalar_one.return_value = 0
    list_result = MagicMock()
    list_result.all.return_value = []
    mock_session.execute.side_effect = [count_result, list_result]

    rows, total = await repo.get_shelters_where_citizen_has_pledges(mock_session, uuid.uuid4())

    assert rows == []
    assert total == 0
