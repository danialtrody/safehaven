from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
import jwt
import os
from uuid import UUID
from typing import AsyncGenerator

from src.database import async_session_maker
from src.repositories.user_repository import UserRepository
from src.models.user_model import UserRole


JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET environment variable is not set.")
JWT_ALGORITHM = "HS256"


# ------------------------------
# DB session dependency
# ------------------------------
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Opens a database session and closes it automatically when the request is done."""
    async with async_session_maker() as session:
        yield session


# ------------------------------
# Extract current user object from JWT
# ------------------------------
async def get_current_user(
    request: Request,
    session: AsyncSession = Depends(get_session),
    repo: UserRepository = Depends(UserRepository),
) -> UUID:
    """Decodes the JWT token from the request header and returns the authenticated user."""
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

        user = await repo.get_by_id(session, user_uuid)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
            )
        if user.is_blocked:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="User is blocked"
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
        session: AsyncSession = Depends(get_session),
        repo: UserRepository = Depends(UserRepository),
        user_id: UUID = Depends(get_current_user)):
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