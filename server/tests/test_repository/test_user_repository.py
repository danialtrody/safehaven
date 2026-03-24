import pytest
import uuid
from unittest.mock import MagicMock

from src.repositories.user_repository import UserRepository
from src.models.user_model import User, UserRole

pytestmark = pytest.mark.asyncio


# ------------------------------
# Fixtures
# ------------------------------
@pytest.fixture
def repo():
    return UserRepository()


def make_user(role: UserRole = UserRole.CITIZEN) -> User:
    return User(
        id=uuid.uuid4(),
        full_name="Test User",
        phone_number="+1234567890",
        password_hash="hash",
        role=role,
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


