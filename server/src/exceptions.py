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


class ShelterNotFoundException(Exception):
    """Raised when a shelter is not found."""
    pass