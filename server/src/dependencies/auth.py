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
async def extract_user_id_from_jwt(
    request: Request,
    repo: UserRepository = Depends(get_user_repository),
) -> UUID:
    """Decodes JWT from cookie, validates user exists; returns user id (UUID)."""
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
            return UUID(user.id)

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
        repo: UserRepository = Depends(get_user_repository),
        user_id: UUID = Depends(extract_user_id_from_jwt),
    ):
        async with async_session_maker() as session:
            user = await repo.get_by_id(session, user_id)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
                )
            if user.role != required_role:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied"
                )
            return user

    return role_checker


# ------------------------------
# Return full User regardless of role (authenticated only)
# ------------------------------
async def get_authenticated_user(
    repo: UserRepository = Depends(get_user_repository),
    user_id: UUID = Depends(extract_user_id_from_jwt),
) -> User:
    async with async_session_maker() as session:
        user = await repo.get_by_id(session, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
            )
        return user