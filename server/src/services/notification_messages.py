from src.models.pledge_model import PledgeStatus


# ── Pledge created ────────────────────────────────────────────────────────────

def pledge_created_citizen(need_title: str, shelter_name: str, quantity: int) -> str:
    return f"*SafeHaven*: Your pledge of {quantity} for '{need_title}' at {shelter_name} has been submitted successfully."


def pledge_created_manager(citizen_name: str, need_title: str, shelter_name: str, quantity: int) -> str:
    return f"*SafeHaven*: {citizen_name} made a new pledge of {quantity} for '{need_title}' at {shelter_name}."


# ── Pledge status updated ─────────────────────────────────────────

_CITIZEN_STATUS_LABEL: dict[PledgeStatus, str] = {
    PledgeStatus.ACTIVE: "approved",
    PledgeStatus.DECLINED: "declined",
    PledgeStatus.FULFILLED: "fulfilled. Thank you!",
}

_MANAGER_STATUS_VERB: dict[PledgeStatus, str] = {
    PledgeStatus.ACTIVE: "approved",
    PledgeStatus.DECLINED: "declined",
    PledgeStatus.FULFILLED: "fulfilled",
}


def pledge_status_citizen(status: PledgeStatus, need_title: str, shelter_name: str, quantity: int) -> str | None:
    label = _CITIZEN_STATUS_LABEL.get(status)
    if label is None:
        return None
    return f"*SafeHaven*: Your pledge of {quantity} for '{need_title}' at {shelter_name} has been {label}."


def pledge_status_manager(status: PledgeStatus, citizen_name: str, need_title: str, quantity: int) -> str | None:
    verb = _MANAGER_STATUS_VERB.get(status)
    if verb is None:
        return None
    return f"*SafeHaven*: You {verb} {citizen_name}'s pledge of {quantity} for '{need_title}'."


# ── Pledge cancelled  ───────────────────────────────────────────────

def pledge_cancelled_citizen(need_title: str, shelter_name: str, quantity: int) -> str:
    return f"*SafeHaven*: You have cancelled your pledge of {quantity} for '{need_title}' at {shelter_name}."


def pledge_cancelled_manager(citizen_name: str, need_title: str, shelter_name: str, quantity: int) -> str:
    return f"*SafeHaven*: {citizen_name} cancelled their pledge of {quantity} for '{need_title}' at {shelter_name}."


# ── Pledge expired by scheduler ───────────────────────────────────────────────

def pledge_expired_citizen(status: PledgeStatus, need_title: str, quantity: int) -> str:
    if status == PledgeStatus.EXPIRED:
        return f"*SafeHaven*: Your pledge of {quantity} for '{need_title}' has expired."
    return f"*SafeHaven*: Your pending pledge of {quantity} for '{need_title}' has been declined (deadline passed)."


def pledge_expired_manager(status: PledgeStatus, citizen_name: str, need_title: str, shelter_name: str, quantity: int) -> str:
    if status == PledgeStatus.EXPIRED:
        return f"*SafeHaven*: {citizen_name}'s pledge of {quantity} for '{need_title}' at {shelter_name} has expired."
    return f"*SafeHaven*: {citizen_name}'s pending pledge of {quantity} for '{need_title}' at {shelter_name} was declined (deadline passed)."


# ── Pledge deadline reminder ─────────────────────────────────────────────────

def pledge_reminder_citizen(need_title: str, shelter_name: str, quantity: int, deadline: str) -> str:
    return f"*SafeHaven*: Reminder — your pledge of {quantity} for '{need_title}' at {shelter_name} is due on {deadline}. Please fulfill it on time."


def pledge_reminder_manager(citizen_name: str, need_title: str, shelter_name: str, quantity: int, deadline: str) -> str:
    return f"*SafeHaven*: Reminder — {citizen_name} has a pledge of {quantity} for '{need_title}' at {shelter_name} due on {deadline}."


# ── Citizen blocked ───────────────────────────────────────────────────────────

def citizen_blocked_citizen(shelter_name: str) -> str:
    return f"*SafeHaven*: You have been blocked from {shelter_name}. Your active pledges there have been cancelled."


def citizen_blocked_manager(citizen_name: str, shelter_name: str) -> str:
    return f"*SafeHaven*: You have blocked {citizen_name} from {shelter_name}."


# ── Citizen unblocked ──────────────────────────────────────────────────────────

def citizen_unblocked_citizen(shelter_name: str) -> str:
    return f"*SafeHaven*: You have been unblocked from {shelter_name}. You can now make pledges there again."


def citizen_unblocked_manager(citizen_name: str, shelter_name: str) -> str:
    return f"*SafeHaven*: You have unblocked {citizen_name} from {shelter_name}."
