class UserAlreadyExistsException(Exception):
    """Raised when trying to register a user with a phone number that already exists."""
    pass


class UserNotFoundException(Exception):
    """Raised when a user is not found or credentials are invalid."""
    pass


class UserBlockedException(Exception):
    """Raised when a blocked user tries to login."""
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


class NeedFullyPledgedException(Exception):
    """Raised when a need has already reached its pledge capacity."""
    pass


class PledgeNotFoundException(Exception):
    """Raised when a pledge is not found."""
    pass


class PledgeOverflowAlreadyReviewedException(Exception):
    """Raised when a manager tries to review overflow on a pledge that has none pending."""
    pass


class InvalidOverflowQuantityException(Exception):
    """Raised when the accepted_quantity exceeds the pledge's overflow_quantity."""
    pass
