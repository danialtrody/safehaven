"""Shared role-based FastAPI dependencies (single registration per role)."""

from src.dependencies.auth import require_role
from src.models.user_model import UserRole

require_manager = require_role(UserRole.MANAGER)
require_citizen = require_role(UserRole.CITIZEN)
