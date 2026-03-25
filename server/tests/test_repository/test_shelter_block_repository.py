import pytest
import uuid
from unittest.mock import MagicMock

from src.repositories.shelter_block_repository import ShelterBlockRepository
from src.models.shelter_block_model import ShelterBlock

pytestmark = pytest.mark.asyncio


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def repo():
    return ShelterBlockRepository()


def make_entry(shelter_id, citizen_id, *, is_blocked=False, no_show_count=0):
    return ShelterBlock(
        shelter_id=str(shelter_id),
        citizen_id=str(citizen_id),
        is_blocked=is_blocked,
        no_show_count=no_show_count,
    )


def mock_result(entry):
    result = MagicMock()
    result.scalar_one_or_none.return_value = entry
    return result


# ------------------------------
# is_blocked
# ------------------------------
async def test_is_blocked_returns_true_when_blocked(repo, mock_session):
    shelter_id = uuid.uuid4()
    citizen_id = uuid.uuid4()
    mock_session.execute.return_value = mock_result(
        make_entry(shelter_id, citizen_id, is_blocked=True)
    )

    assert await repo.is_blocked(mock_session, shelter_id, citizen_id) is True


async def test_is_blocked_returns_false_when_entry_exists_but_not_blocked(repo, mock_session):
    shelter_id = uuid.uuid4()
    citizen_id = uuid.uuid4()
    mock_session.execute.return_value = mock_result(
        make_entry(shelter_id, citizen_id, is_blocked=False)
    )

    assert await repo.is_blocked(mock_session, shelter_id, citizen_id) is False


async def test_is_blocked_returns_false_when_no_entry(repo, mock_session):
    mock_session.execute.return_value = mock_result(None)

    assert await repo.is_blocked(mock_session, uuid.uuid4(), uuid.uuid4()) is False


# ------------------------------
# block
# ------------------------------
async def test_block_sets_is_blocked_true_on_existing_entry(repo, mock_session):
    shelter_id = uuid.uuid4()
    citizen_id = uuid.uuid4()
    entry = make_entry(shelter_id, citizen_id, is_blocked=False)
    mock_session.execute.return_value = mock_result(entry)

    returned = await repo.block(mock_session, shelter_id, citizen_id)

    assert returned.is_blocked is True
    mock_session.flush.assert_awaited()


async def test_block_creates_new_entry_when_not_exists(repo, mock_session):
    mock_session.execute.return_value = mock_result(None)

    returned = await repo.block(mock_session, uuid.uuid4(), uuid.uuid4())

    assert returned.is_blocked is True
    mock_session.add.assert_called_once()


# ------------------------------
# unblock
# ------------------------------
async def test_unblock_resets_is_blocked_and_no_show_count(repo, mock_session):
    shelter_id = uuid.uuid4()
    citizen_id = uuid.uuid4()
    entry = make_entry(shelter_id, citizen_id, is_blocked=True, no_show_count=3)
    mock_session.execute.return_value = mock_result(entry)

    returned = await repo.unblock(mock_session, shelter_id, citizen_id)

    assert returned.is_blocked is False
    assert returned.no_show_count == 0
    mock_session.flush.assert_awaited()


async def test_unblock_creates_new_entry_when_not_exists(repo, mock_session):
    mock_session.execute.return_value = mock_result(None)

    returned = await repo.unblock(mock_session, uuid.uuid4(), uuid.uuid4())

    assert returned.is_blocked is False
    assert returned.no_show_count == 0
    mock_session.add.assert_called_once()


# ------------------------------
# increment_no_show
# ------------------------------
async def test_increment_no_show_increments_count_on_existing_entry(repo, mock_session):
    shelter_id = uuid.uuid4()
    citizen_id = uuid.uuid4()
    entry = make_entry(shelter_id, citizen_id, no_show_count=1)
    mock_session.execute.return_value = mock_result(entry)

    returned = await repo.increment_no_show(mock_session, shelter_id, citizen_id)

    assert returned.no_show_count == 2
    mock_session.flush.assert_awaited()


async def test_increment_no_show_creates_entry_and_starts_at_one_when_not_exists(repo, mock_session):
    mock_session.execute.return_value = mock_result(None)

    returned = await repo.increment_no_show(mock_session, uuid.uuid4(), uuid.uuid4())

    assert returned.no_show_count == 1
    mock_session.add.assert_called_once()
