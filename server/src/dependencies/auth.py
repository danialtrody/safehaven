from fastapi import Depends, HTTPException, status, Request
import jwt
import os
from uuid import UUID
from dotenv import load_dotenv

from src.database import async_session_maker
from src.repositories.user_repository import UserRepository, get_user_repository
from src.models.user_model import User, UserRole

load_dotenv()
JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET environment variable is not set.")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM")
if not JWT_ALGORITHM:
    raise RuntimeError("JWT_ALGORITHM environment variable is not set.")


# ------------------------------
# Extract current user ID from JWT
# ------------------------------
async def get_authenticated_user_by_jwt(
    request: Request,
    repo: UserRepository = Depends(get_user_repository),
) -> User:
    """Decodes JWT from cookie, validates user exists; returns full User object."""
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )

    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )
        try:
            user_uuid = UUID(user_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )

        async with async_session_maker() as session:
            user = await repo.get_by_id(session, user_uuid)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
                )
            return user

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired"
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )


# ------------------------------
# Role requirement dependency
# ------------------------------
def require_role(required_role: UserRole):
    """Returns a dependency that blocks the request if the current user does not have the required role."""

    async def role_checker(
        user: User = Depends(get_authenticated_user_by_jwt),
    ):
        if user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied"
            )
        return user

    return role_checker