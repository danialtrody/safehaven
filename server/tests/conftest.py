import pytest
from unittest.mock import AsyncMock

# Import all SQLAlchemy models once so their mappers are registered
# before any test instantiates a model object.
from src.models.user_model import User  # noqa: F401
from src.models.shelter_model import Shelter  # noqa: F401
from src.models.category_model import Category  # noqa: F401
from src.models.need_model import Need  # noqa: F401
from src.models.pledge_model import Pledge  # noqa: F401


@pytest.fixture
def mock_service():
    return AsyncMock()
