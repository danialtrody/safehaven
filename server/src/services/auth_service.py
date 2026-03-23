import os
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from passlib.context import CryptContext
import jwt
from dotenv import load_dotenv

from src.repositories.user_repository import UserRepository, get_user_repository
from src.repositories.shelter_repository import ShelterRepository, get_shelter_repository
from src.models.shelter_model import Shelter
from src.dto.auth_dto import (
    RegisterRequestDTO,
    RegisterResponseDTO,
    LoginRequestDTO,
    LoginResponseDTO,
)
from src.dto.shelter_dto import CreateShelterRequestDTO
from src.models.user_model import User, UserRole
from src.database import async_session_maker
from src.exceptions import (
    UserAlreadyExistsException,
    UserNotFoundException,
    UserBlockedException,
    InvalidRegistrationDataException,
)


load_dotenv()


class AuthService:

    def __init__(
        self,
        repo: Optional[UserRepository] = None,
        shelter_repo: Optional[ShelterRepository] = None,
        session_maker: Optional[async_sessionmaker[AsyncSession]] = None,
        jwt_secret: Optional[str] = None,
        jwt_algorithm: str = "HS256",
        jwt_expire_minutes: int = 60,
    ) -> None:
        self.repo = repo or UserRepository()
        self.shelter_repo = shelter_repo or ShelterRepository()
        self.session_maker = session_maker or async_session_maker
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        resolved_secret = jwt_secret or os.getenv("JWT_SECRET")
        if not resolved_secret:
            raise RuntimeError("JWT_SECRET environment variable is not set.")
        self.jwt_secret = resolved_secret
        self.jwt_algorithm = jwt_algorithm
        self.jwt_expire_minutes = jwt_expire_minutes

    @staticmethod
    def _validate_register_payload(data: RegisterRequestDTO) -> None:
        if data.role == UserRole.MANAGER and data.shelter is None:
            raise InvalidRegistrationDataException(
                "Shelter data is required when role is MANAGER"
            )
        if data.role == UserRole.CITIZEN and data.shelter is not None:
            raise InvalidRegistrationDataException(
                "Shelter data is not allowed when role is CITIZEN"
            )

    async def _create_manager_shelter(
        self,
        session: AsyncSession,
        manager: User,
        shelter_data: CreateShelterRequestDTO,
    ) -> Shelter:
        shelter = Shelter(
            name=shelter_data.name,
            street=shelter_data.address.street,
            city=shelter_data.address.city,
            zip_code=shelter_data.address.zip_code,
            latitude=shelter_data.latitude,
            longitude=shelter_data.longitude,
            max_capacity=shelter_data.max_capacity,
            status=shelter_data.status,
            is_wheelchair_accessible=shelter_data.is_wheelchair_accessible,
            contact_phone=shelter_data.contact_phone,
            pet_friendly=shelter_data.pet_friendly,
            opening_hours=shelter_data.opening_hours,
            manager_id=str(manager.id),
        )
        return await self.shelter_repo.create(session, shelter)

    async def _authenticate_user(self, session: AsyncSession, data: LoginRequestDTO) -> User:
        user = await self.repo.get_by_phone_number(session, data.phone_number)
        if not user:
            raise UserNotFoundException("Invalid credentials")
        if not self.pwd_context.verify(data.password, user.password_hash):
            raise UserNotFoundException("Invalid credentials")
        if user.is_blocked:
            raise UserBlockedException("User is blocked")
        return user

    def _build_access_token(self, user: User) -> str:
        expire = datetime.now(timezone.utc) + timedelta(minutes=self.jwt_expire_minutes)
        payload = {
            "sub": str(user.id),
            "role": user.role.value,
            "exp": int(expire.timestamp()),
        }
        return jwt.encode(payload, self.jwt_secret, algorithm=self.jwt_algorithm)

    async def _resolve_manager_shelter_id(
        self, session: AsyncSession, user: User
    ) -> str | None:
        if user.role != UserRole.MANAGER:
            return None
        shelter = await self.shelter_repo.get_by_manager_id(session, str(user.id))
        return shelter.id if shelter else None

    async def register(self, data: RegisterRequestDTO) -> RegisterResponseDTO:
        self._validate_register_payload(data)

        async with self.session_maker() as session:
            async with session.begin():
                existing_user = await self.repo.get_by_phone_number(
                    session, data.phone_number
                )
                if existing_user:
                    raise UserAlreadyExistsException(
                        "A user with this phone number already exists"
                    )

                hashed_password = self.pwd_context.hash(data.password)
                user = User(
                    full_name=data.full_name,
                    phone_number=data.phone_number,
                    password_hash=hashed_password,
                    role=data.role,
                )
                created_user = await self.repo.create(session, user)

                # --------------------------------------------------
                # If the user is a MANAGER — auto-create a shelter
                # --------------------------------------------------
                if data.role == UserRole.MANAGER:
                    await self._create_manager_shelter(
                        session=session,
                        manager=created_user,
                        shelter_data=data.shelter,
                    )

            return RegisterResponseDTO.model_validate(created_user)

    # ------------------------------
    # Login
    # ------------------------------
    async def login(self, data: LoginRequestDTO) -> tuple[LoginResponseDTO, str]:
        async with self.session_maker() as session:
            user = await self._authenticate_user(session, data)
            token = self._build_access_token(user)
            shelter_id = await self._resolve_manager_shelter_id(session, user)

            return LoginResponseDTO(
                id=user.id,
                full_name=user.full_name,
                phone_number=user.phone_number,
                role=user.role,
                is_blocked=user.is_blocked,
                no_show_count=user.no_show_count,
                shelter_id=shelter_id,
            ), token

# ------------------------------
# Factory function
# ------------------------------
@lru_cache
def get_auth_service() -> AuthService:
    return AuthService(
        repo=get_user_repository(),
        shelter_repo=get_shelter_repository(),
        jwt_secret=os.getenv("JWT_SECRET"),
    )