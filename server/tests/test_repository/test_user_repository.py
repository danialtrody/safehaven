import pytest
import uuid
from unittest.mock import AsyncMock, MagicMock

from src.repositories.user_repository import UserRepository
from src.models.user_model import User, UserRole

pytestmark = pytest.mark.asyncio


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def repo():
    return UserRepository()


@pytest.fixture
def mock_session():
    session = AsyncMock()
    session.add = MagicMock()
    return session


def make_user(role: UserRole = UserRole.CITIZEN) -> User:
    return User(
        id=uuid.uuid4(),
        full_name="Test User",
        phone_number="+1234567890",
        password_hash="hash",
        role=role,
        is_blocked=False,
        no_show_count=0,
    )


# ------------------------------
# get_by_phone_number
# ------------------------------
async def test_get_by_phone_number_found(repo, mock_session):
    user = make_user()
    result = MagicMock()
    result.scalar_one_or_none.return_value = user
    mock_session.execute.return_value = result

    found = await repo.get_by_phone_number(mock_session, "+1234567890")

    assert found is user
    mock_session.execute.assert_awaited_once()


async def test_get_by_phone_number_not_found(repo, mock_session):
    result = MagicMock()
    result.scalar_one_or_none.return_value = None
    mock_session.execute.return_value = result

    found = await repo.get_by_phone_number(mock_session, "+0000000000")

    assert found is None


# ------------------------------
# increment_no_show_count
# ------------------------------
async def test_increment_no_show_count_returns_updated_user(repo, mock_session):
    user = make_user()
    user.no_show_count = 1

    result = MagicMock()
    result.scalar_one_or_none.return_value = user
    mock_session.execute.return_value = result

    returned = await repo.increment_no_show_count(mock_session, user.id)

    
    assert mock_session.execute.await_count == 2
    mock_session.flush.assert_awaited_once()
    assert returned is user


async def test_increment_no_show_count_user_not_found(repo, mock_session):
    result = MagicMock()
    result.scalar_one_or_none.return_value = None
    mock_session.execute.return_value = result

    returned = await repo.increment_no_show_count(mock_session, uuid.uuid4())

    assert returned is None


# ------------------------------
# update_profile
# ------------------------------
async def test_update_profile_returns_updated_user(repo, mock_session):
    user = make_user()
    result = MagicMock()
    result.scalar_one_or_none.return_value = user
    mock_session.execute.return_value = result

    returned = await repo.update_profile(
        mock_session, user.id, {"full_name": "New Name"}
    )

    assert returned is user
    assert mock_session.execute.await_count == 2
    mock_session.flush.assert_awaited_once()


async def test_update_profile_user_not_found(repo, mock_session):
    result = MagicMock()
    result.scalar_one_or_none.return_value = None
    mock_session.execute.return_value = result

    returned = await repo.update_profile(
        mock_session, uuid.uuid4(), {"full_name": "Ghost"}
    )

    assert returned is None


# ------------------------------
# set_block_status
# ------------------------------
async def test_set_block_status_blocks_user(repo, mock_session):
    user = make_user()
    user.is_blocked = True
    result = MagicMock()
    result.scalar_one_or_none.return_value = user
    mock_session.execute.return_value = result

    returned = await repo.set_block_status(mock_session, user.id, {"is_blocked": True})

    assert returned is user
    assert mock_session.execute.await_count == 2
    mock_session.flush.assert_awaited_once()


async def test_set_block_status_unblocks_user(repo, mock_session):
    user = make_user()
    user.is_blocked = False
    result = MagicMock()
    result.scalar_one_or_none.return_value = user
    mock_session.execute.return_value = result

    returned = await repo.set_block_status(mock_session, user.id, {"is_blocked": False, "no_show_count": 0})

    assert returned is user
    assert returned.is_blocked is False
