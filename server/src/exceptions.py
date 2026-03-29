class UserAlreadyExistsException(Exception):
    """Raised when trying to register a user with a phone number that already exists."""
    pass


class UserNotFoundException(Exception):
    """Raised when a user is not found or credentials are invalid."""
    pass


class PermissionDeniedException(Exception):
    """Raised when a user tries to perform an action without sufficient permissions."""
    pass


class InvalidRegistrationDataException(Exception):
    """Raised when registration payload does not match the selected role."""
    pass


class CategoryAlreadyExistsException(Exception):
    """Raised when trying to create a category with a name that already exists."""
    pass


class CategoryNotFoundException(Exception):
    """Raised when a category is not found."""
    pass


class ShelterNotFoundException(Exception):
    """Raised when a shelter is not found."""
    pass

class NeedNotFoundException(Exception):
    """Raised when a need is not found or does not belong to the given shelter."""
    pass


class NeedAlreadyExistsException(Exception):
    """Raised when a need with the same title already exists in the shelter."""
    pass


class NeedHasPledgesException(Exception):
    """Raised when a need cannot be deleted because pledges reference it."""
    pass


class NeedFullyPledgedException(Exception):
    """Raised when a need has already reached its pledge capacity."""
    pass


class PledgeNotFoundException(Exception):
    """Raised when a pledge is not found."""
    pass


class PledgePendingAlreadyExistsException(Exception):
    """Raised when a citizen creates an overflow pledge but one already exists for this need."""
    pass


class CitizenBlockedAtShelterException(Exception):
    """Raised when a blocked citizen tries to perform an action on the shelter that blocked them."""
    pass


class InvalidPledgeStatusTransitionException(Exception):
    """Raised when a requested pledge status transition is not allowed."""
    pass

