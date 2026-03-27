from src.models.pledge_model import PledgeStatus
from src.services import notification_messages as msgs


# ── pledge_created ────────────────────────────────────────────────────────────

def test_pledge_created_citizen_contains_key_info():
    result = msgs.pledge_created_citizen("Water bottles", "City Shelter", 5)
    assert result.startswith("*SafeHaven*")
    assert "Water bottles" in result
    assert "City Shelter" in result
    assert "5" in result


def test_pledge_created_manager_contains_key_info():
    result = msgs.pledge_created_manager("John Doe", "Water bottles", "City Shelter", 10)
    assert result.startswith("*SafeHaven*")
    assert "John Doe" in result
    assert "Water bottles" in result
    assert "City Shelter" in result
    assert "10" in result


# ── pledge_status_citizen ─────────────────────────────────────────────────────

def test_pledge_status_citizen_active_says_approved():
    result = msgs.pledge_status_citizen(PledgeStatus.ACTIVE, "Food packs", "Shelter A", 3)
    assert result is not None
    assert "approved" in result
    assert "Food packs" in result
    assert "Shelter A" in result
    assert "3" in result


def test_pledge_status_citizen_declined_says_declined():
    result = msgs.pledge_status_citizen(PledgeStatus.DECLINED, "Food packs", "Shelter A", 3)
    assert result is not None
    assert "declined" in result


def test_pledge_status_citizen_fulfilled_says_fulfilled():
    result = msgs.pledge_status_citizen(PledgeStatus.FULFILLED, "Food packs", "Shelter A", 3)
    assert result is not None
    assert "fulfilled" in result


def test_pledge_status_citizen_returns_none_for_cancelled():
    assert msgs.pledge_status_citizen(PledgeStatus.CANCELLED, "Food", "Shelter", 1) is None


def test_pledge_status_citizen_returns_none_for_expired():
    assert msgs.pledge_status_citizen(PledgeStatus.EXPIRED, "Food", "Shelter", 1) is None


def test_pledge_status_citizen_returns_none_for_pending():
    assert msgs.pledge_status_citizen(PledgeStatus.PENDING, "Food", "Shelter", 1) is None


# ── pledge_status_manager ─────────────────────────────────────────────────────

def test_pledge_status_manager_active_says_approved():
    result = msgs.pledge_status_manager(PledgeStatus.ACTIVE, "Jane Smith", "Food packs", 3)
    assert result is not None
    assert "approved" in result
    assert "Jane Smith" in result
    assert "Food packs" in result
    assert "3" in result


def test_pledge_status_manager_declined_says_declined():
    result = msgs.pledge_status_manager(PledgeStatus.DECLINED, "Jane Smith", "Food packs", 3)
    assert result is not None
    assert "declined" in result
    assert "Jane Smith" in result


def test_pledge_status_manager_fulfilled_says_fulfilled():
    result = msgs.pledge_status_manager(PledgeStatus.FULFILLED, "Jane Smith", "Food packs", 3)
    assert result is not None
    assert "fulfilled" in result


def test_pledge_status_manager_returns_none_for_cancelled():
    assert msgs.pledge_status_manager(PledgeStatus.CANCELLED, "Jane", "Food", 1) is None


def test_pledge_status_manager_returns_none_for_expired():
    assert msgs.pledge_status_manager(PledgeStatus.EXPIRED, "Jane", "Food", 1) is None


# ── pledge_cancelled ──────────────────────────────────────────────────────────

def test_pledge_cancelled_citizen_contains_key_info():
    result = msgs.pledge_cancelled_citizen("Blankets", "Shelter B", 7)
    assert result.startswith("*SafeHaven*")
    assert "cancelled" in result.lower()
    assert "Blankets" in result
    assert "Shelter B" in result
    assert "7" in result


def test_pledge_cancelled_manager_contains_key_info():
    result = msgs.pledge_cancelled_manager("Alice", "Blankets", "Shelter B", 7)
    assert result.startswith("*SafeHaven*")
    assert "cancelled" in result.lower()
    assert "Alice" in result
    assert "Blankets" in result


# ── pledge_expired ────────────────────────────────────────────────────────────

def test_pledge_expired_citizen_expired_status():
    result = msgs.pledge_expired_citizen(PledgeStatus.EXPIRED, "Medicine", 4)
    assert result.startswith("*SafeHaven*")
    assert "expired" in result.lower()
    assert "Medicine" in result
    assert "4" in result


def test_pledge_expired_citizen_declined_status_mentions_deadline():
    result = msgs.pledge_expired_citizen(PledgeStatus.DECLINED, "Medicine", 4)
    assert result.startswith("*SafeHaven*")
    assert "declined" in result.lower() or "deadline" in result.lower()
    assert "Medicine" in result


def test_pledge_expired_manager_expired_status():
    result = msgs.pledge_expired_manager(PledgeStatus.EXPIRED, "Bob", "Medicine", "Shelter C", 4)
    assert result.startswith("*SafeHaven*")
    assert "expired" in result.lower()
    assert "Bob" in result
    assert "Medicine" in result
    assert "Shelter C" in result


def test_pledge_expired_manager_declined_status_mentions_deadline():
    result = msgs.pledge_expired_manager(PledgeStatus.DECLINED, "Bob", "Medicine", "Shelter C", 4)
    assert result.startswith("*SafeHaven*")
    assert "deadline" in result.lower()
    assert "Bob" in result


# ── blocking / unblocking ─────────────────────────────────────────────────────

def test_citizen_blocked_citizen_contains_shelter():
    result = msgs.citizen_blocked_citizen("Safe Shelter")
    assert result.startswith("*SafeHaven*")
    assert "blocked" in result.lower()
    assert "Safe Shelter" in result


def test_citizen_blocked_manager_contains_citizen_and_shelter():
    result = msgs.citizen_blocked_manager("Tom Jones", "Safe Shelter")
    assert result.startswith("*SafeHaven*")
    assert "blocked" in result.lower()
    assert "Tom Jones" in result
    assert "Safe Shelter" in result


def test_citizen_unblocked_citizen_contains_shelter():
    result = msgs.citizen_unblocked_citizen("Safe Shelter")
    assert result.startswith("*SafeHaven*")
    assert "unblocked" in result.lower()
    assert "Safe Shelter" in result


def test_citizen_unblocked_manager_contains_citizen_and_shelter():
    result = msgs.citizen_unblocked_manager("Tom Jones", "Safe Shelter")
    assert result.startswith("*SafeHaven*")
    assert "unblocked" in result.lower()
    assert "Tom Jones" in result
    assert "Safe Shelter" in result
