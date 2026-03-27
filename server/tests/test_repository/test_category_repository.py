import pytest
from unittest.mock import MagicMock

from src.repositories.category_repository import CategoryRepository
from src.models.category_model import Category

pytestmark = pytest.mark.asyncio


# ------------------------------
# Fixtures & helpers
# ------------------------------
@pytest.fixture
def repo():
    return CategoryRepository()


def make_category(name: str = "Food") -> Category:
    import uuid
    return Category(id=str(uuid.uuid4()), name=name)


def _scalar_one_or_none(value) -> MagicMock:
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _scalars_all(items: list) -> MagicMock:
    r = MagicMock()
    r.scalars.return_value.all.return_value = items
    return r


# ------------------------------
# get_by_name
# ------------------------------
async def test_get_by_name_found(repo, mock_session):
    cat = make_category("Food")
    mock_session.execute.return_value = _scalar_one_or_none(cat)

    result = await repo.get_by_name(mock_session, "Food")

    assert result is cat
    mock_session.execute.assert_awaited_once()


async def test_get_by_name_not_found(repo, mock_session):
    mock_session.execute.return_value = _scalar_one_or_none(None)

    result = await repo.get_by_name(mock_session, "NonExistent")

    assert result is None


async def test_get_by_name_case_insensitive(repo, mock_session):
    # The query uses func.lower() on both sides — "FOOD" should match "food".
    # We verify the method calls execute (delegates case folding to SQL) and
    # returns whatever the DB returns, regardless of input casing.
    cat = make_category("food")
    mock_session.execute.return_value = _scalar_one_or_none(cat)

    result = await repo.get_by_name(mock_session, "FOOD")

    assert result is cat
    mock_session.execute.assert_awaited_once()


# ------------------------------
# get_all_categories
# ------------------------------
async def test_get_all_categories_returns_list(repo, mock_session):
    cats = [make_category("Clothing"), make_category("Food"), make_category("Water")]
    mock_session.execute.return_value = _scalars_all(cats)

    result = await repo.get_all_categories(mock_session)

    assert result == cats
    mock_session.execute.assert_awaited_once()


async def test_get_all_categories_empty(repo, mock_session):
    mock_session.execute.return_value = _scalars_all([])

    result = await repo.get_all_categories(mock_session)

    assert result == []


async def test_get_all_categories_pagination(repo, mock_session):
    cats = [make_category("Food")]
    mock_session.execute.return_value = _scalars_all(cats)

    result = await repo.get_all_categories(mock_session, page=2, limit=10)

    assert result == cats
    mock_session.execute.assert_awaited_once()
