import uuid
import pytest
from unittest.mock import MagicMock, AsyncMock

from src.repositories.need_repository import NeedRepository
from src.models.need_model import Need, NeedPriority
from src.models.category_model import Category

pytestmark = pytest.mark.asyncio


# ------------------------------
# Fixtures & helpers
# ------------------------------
@pytest.fixture
def repo():
    return NeedRepository()


def make_need(
    *,
    shelter_id: str | None = None,
    category_id: str | None = None,
    priority: NeedPriority = NeedPriority.NORMAL,
    quantity_needed: int = 10,
    quantity_pledged: int = 0,
    current_quantity: int = 0,
) -> Need:
    return Need(
        id=str(uuid.uuid4()),
        title="Test Need",
        description="desc",
        shelter_id=shelter_id or str(uuid.uuid4()),
        category_id=category_id or str(uuid.uuid4()),
        priority=priority,
        quantity_needed=quantity_needed,
        quantity_pledged=quantity_pledged,
        current_quantity=current_quantity,
    )


def make_category(name: str = "Food") -> Category:
    return Category(id=str(uuid.uuid4()), name=name)


def _scalar_one_or_none(value) -> MagicMock:
    r = MagicMock()
    r.scalar_one_or_none.return_value = value
    return r


def _scalar_one(value) -> MagicMock:
    r = MagicMock()
    r.scalar_one.return_value = value
    return r


def _scalars_all(items: list) -> MagicMock:
    r = MagicMock()
    r.scalars.return_value.all.return_value = items
    return r


def _rowcount(n: int) -> MagicMock:
    r = MagicMock()
    r.rowcount = n
    return r


# ------------------------------
# get_by_id_for_update
# ------------------------------
async def test_get_by_id_for_update_found(repo, mock_session):
    need = make_need()
    mock_session.execute.return_value = _scalar_one_or_none(need)

    result = await repo.get_by_id_for_update(mock_session, uuid.UUID(need.id))

    assert result is need
    mock_session.execute.assert_awaited_once()


async def test_get_by_id_for_update_not_found(repo, mock_session):
    mock_session.execute.return_value = _scalar_one_or_none(None)

    result = await repo.get_by_id_for_update(mock_session, uuid.uuid4())

    assert result is None


# ------------------------------
# get_shelter_needs — no filters
# ------------------------------
async def test_get_shelter_needs_no_filters(repo, mock_session):
    shelter_id = uuid.uuid4()
    needs = [make_need(shelter_id=str(shelter_id)), make_need(shelter_id=str(shelter_id))]
    mock_session.execute.side_effect = [
        _scalar_one(2),        # count query
        _scalars_all(needs),   # list query
    ]

    result, total = await repo.get_shelter_needs(mock_session, shelter_id)

    assert result == needs
    assert total == 2
    assert mock_session.execute.await_count == 2


async def test_get_shelter_needs_empty(repo, mock_session):
    mock_session.execute.side_effect = [
        _scalar_one(0),
        _scalars_all([]),
    ]

    result, total = await repo.get_shelter_needs(mock_session, uuid.uuid4())

    assert result == []
    assert total == 0


# ------------------------------
# get_shelter_needs — with filters
# ------------------------------
async def test_get_shelter_needs_with_priority_filter(repo, mock_session):
    shelter_id = uuid.uuid4()
    need = make_need(shelter_id=str(shelter_id), priority=NeedPriority.CRITICAL)
    mock_session.execute.side_effect = [
        _scalar_one(1),
        _scalars_all([need]),
    ]

    result, total = await repo.get_shelter_needs(
        mock_session, shelter_id, priority=NeedPriority.CRITICAL
    )

    assert total == 1
    assert result[0].priority == NeedPriority.CRITICAL


async def test_get_shelter_needs_with_category_ids_filter(repo, mock_session):
    shelter_id = uuid.uuid4()
    cat_id = uuid.uuid4()
    need = make_need(shelter_id=str(shelter_id), category_id=str(cat_id))
    mock_session.execute.side_effect = [
        _scalar_one(1),
        _scalars_all([need]),
    ]

    result, total = await repo.get_shelter_needs(
        mock_session, shelter_id, category_ids=[cat_id]
    )

    assert total == 1
    assert result[0].category_id == str(cat_id)


async def test_get_shelter_needs_only_not_full_filter(repo, mock_session):
    shelter_id = uuid.uuid4()
    # quantity_needed=10, current_quantity=2, quantity_pledged=3 → remaining=5, not full
    need = make_need(shelter_id=str(shelter_id), quantity_needed=10, current_quantity=2, quantity_pledged=3)
    mock_session.execute.side_effect = [
        _scalar_one(1),
        _scalars_all([need]),
    ]

    result, total = await repo.get_shelter_needs(
        mock_session, shelter_id, only_not_full=True
    )

    assert total == 1
    assert len(result) == 1


async def test_get_shelter_needs_pagination(repo, mock_session):
    shelter_id = uuid.uuid4()
    mock_session.execute.side_effect = [
        _scalar_one(50),
        _scalars_all([make_need(shelter_id=str(shelter_id))]),
    ]

    result, total = await repo.get_shelter_needs(mock_session, shelter_id, page=3, limit=10)

    assert total == 50
    assert len(result) == 1


# ------------------------------
# get_shelter_need_categories
# ------------------------------
async def test_get_shelter_need_categories_returns_categories(repo, mock_session):
    shelter_id = uuid.uuid4()
    cats = [make_category("Food"), make_category("Water")]
    mock_session.execute.return_value = _scalars_all(cats)

    result = await repo.get_shelter_need_categories(mock_session, shelter_id)

    assert result == cats
    mock_session.execute.assert_awaited_once()


async def test_get_shelter_need_categories_empty(repo, mock_session):
    mock_session.execute.return_value = _scalars_all([])

    result = await repo.get_shelter_need_categories(mock_session, uuid.uuid4())

    assert result == []


async def test_get_shelter_need_categories_only_not_full(repo, mock_session):
    shelter_id = uuid.uuid4()
    cat = make_category("Clothes")
    mock_session.execute.return_value = _scalars_all([cat])

    result = await repo.get_shelter_need_categories(mock_session, shelter_id, only_not_full=True)

    assert len(result) == 1
    assert result[0].name == "Clothes"


# ------------------------------
# delete_need_if_no_pledges
# ------------------------------
async def test_delete_need_if_no_pledges_deleted(repo, mock_session):
    shelter_id = uuid.uuid4()
    need_id = uuid.uuid4()
    # DELETE removes 1 row → "deleted"
    mock_session.execute.return_value = _rowcount(1)

    result = await repo.delete_need_if_no_pledges(mock_session, shelter_id, need_id)

    assert result == "deleted"
    mock_session.flush.assert_awaited_once()


async def test_delete_need_if_no_pledges_has_pledges(repo, mock_session):
    shelter_id = uuid.uuid4()
    need_id = uuid.uuid4()
    # DELETE removes 0 rows; follow-up SELECT finds the need still exists → "has_pledges"
    delete_result = _rowcount(0)
    select_result = _scalar_one_or_none(str(need_id))  # still present in DB
    mock_session.execute.side_effect = [delete_result, select_result]

    result = await repo.delete_need_if_no_pledges(mock_session, shelter_id, need_id)

    assert result == "has_pledges"
    assert mock_session.execute.await_count == 2
    mock_session.flush.assert_awaited_once()


async def test_delete_need_if_no_pledges_not_found(repo, mock_session):
    shelter_id = uuid.uuid4()
    need_id = uuid.uuid4()
    # DELETE removes 0 rows; follow-up SELECT finds nothing → "not_found"
    delete_result = _rowcount(0)
    select_result = _scalar_one_or_none(None)
    mock_session.execute.side_effect = [delete_result, select_result]

    result = await repo.delete_need_if_no_pledges(mock_session, shelter_id, need_id)

    assert result == "not_found"
    assert mock_session.execute.await_count == 2
