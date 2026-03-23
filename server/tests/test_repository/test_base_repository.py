import pytest
import uuid
from unittest.mock import AsyncMock, MagicMock

from src.repositories.base_repository import BaseRepository
from src.models.user_model import User, UserRole

pytestmark = pytest.mark.asyncio


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def repo():
    return BaseRepository(User)


@pytest.fixture
def mock_session():
    session = AsyncMock()
    session.add = MagicMock()
    return session


def make_user() -> User:
    return User(
        id=uuid.uuid4(),
        full_name="Test User",
        phone_number="+1234567890",
        password_hash="hash",
        role=UserRole.CITIZEN,
        no_show_count=0,
    )


# ------------------------------
# get_by_id
# ------------------------------
async def test_get_by_id_found(repo, mock_session):
    user = make_user()
    result = MagicMock()
    result.scalar_one_or_none.return_value = user
    mock_session.execute.return_value = result

    found = await repo.get_by_id(mock_session, user.id)

    assert found is user
    mock_session.execute.assert_awaited_once()


async def test_get_by_id_not_found(repo, mock_session):
    result = MagicMock()
    result.scalar_one_or_none.return_value = None
    mock_session.execute.return_value = result

    found = await repo.get_by_id(mock_session, uuid.uuid4())

    assert found is None


# ------------------------------
# get_all
# ------------------------------
async def test_get_all_returns_all_rows(repo, mock_session):
    users = [make_user(), make_user()]
    result = MagicMock()
    result.scalars.return_value.all.return_value = users
    mock_session.execute.return_value = result

    found = await repo.get_all(mock_session)

    assert found == users
    mock_session.execute.assert_awaited_once()


async def test_get_all_empty(repo, mock_session):
    result = MagicMock()
    result.scalars.return_value.all.return_value = []
    mock_session.execute.return_value = result

    found = await repo.get_all(mock_session)

    assert found == []


# ------------------------------
# count
# ------------------------------
async def test_count_no_filters(repo, mock_session):
    result = MagicMock()
    result.scalar_one.return_value = 5
    mock_session.execute.return_value = result

    n = await repo.count(mock_session)

    assert n == 5
    mock_session.execute.assert_awaited_once()


async def test_count_with_where(repo, mock_session):
    result = MagicMock()
    result.scalar_one.return_value = 1
    mock_session.execute.return_value = result

    n = await repo.count(mock_session, User.phone_number == "+123")

    assert n == 1
    mock_session.execute.assert_awaited_once()


# ------------------------------
# create
# ------------------------------
async def test_create_adds_flushes_and_refreshes(repo, mock_session):
    user = make_user()

    returned = await repo.create(mock_session, user)

    mock_session.add.assert_called_once_with(user)
    mock_session.flush.assert_awaited_once()
    mock_session.refresh.assert_awaited_once_with(user)
    assert returned is user


# ------------------------------
# update
# ------------------------------
async def test_update_executes_and_returns_updated_object(repo, mock_session):
    user = make_user()
    result = MagicMock()
    result.scalar_one_or_none.return_value = user
    mock_session.execute.return_value = result

    updated = await repo.update(mock_session, user.id, {"full_name": "New Name"})

    
    assert mock_session.execute.await_count == 2
    mock_session.flush.assert_awaited_once()
    assert updated is user


async def test_update_returns_none_when_not_found(repo, mock_session):
    result = MagicMock()
    result.scalar_one_or_none.return_value = None
    mock_session.execute.return_value = result

    updated = await repo.update(mock_session, uuid.uuid4(), {"full_name": "Ghost"})

    assert updated is None


# ------------------------------
# delete
# ------------------------------
async def test_delete_existing_returns_true(repo, mock_session):
    result = MagicMock()
    result.rowcount = 1
    mock_session.execute.return_value = result

    deleted = await repo.delete(mock_session, uuid.uuid4())

    assert deleted is True
    mock_session.flush.assert_awaited_once()


async def test_delete_not_found_returns_false(repo, mock_session):
    result = MagicMock()
    result.rowcount = 0
    mock_session.execute.return_value = result

    deleted = await repo.delete(mock_session, uuid.uuid4())

    assert deleted is False
