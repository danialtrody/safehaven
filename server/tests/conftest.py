import pytest
from unittest.mock import AsyncMock, MagicMock


# Import all SQLAlchemy models once so their mappers are registered
# before any test instantiates a model object.
from src.models.user_model import User  # noqa: F401
from src.models.shelter_model import Shelter  # noqa: F401
from src.models.category_model import Category  # noqa: F401
from src.models.need_model import Need  # noqa: F401
from src.models.pledge_model import Pledge  # noqa: F401
from src.models.shelter_block_model import ShelterBlock  # noqa: F401



@pytest.fixture
def mock_service():
    return AsyncMock()

@pytest.fixture
def mock_session():
    """
    AsyncSession mock covering both repository and service test needs:
    - session.add is a sync MagicMock (SQLAlchemy add() is not a coroutine)
    - session.begin() returns a working async context manager
    """
    session = AsyncMock()
    session.add = MagicMock()
    begin_cm = AsyncMock()
    begin_cm.__aenter__ = AsyncMock(return_value=None)
    begin_cm.__aexit__ = AsyncMock(return_value=False)
    session.begin = MagicMock(return_value=begin_cm)
    return session

