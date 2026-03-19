from fastapi import APIRouter, Depends, HTTPException, status, Response

from src.services.auth_service import get_auth_service, AuthService
from src.dto.auth_dto import (
    RegisterRequestDTO,
    RegisterResponseDTO,
    LoginRequestDTO,
    LoginResponseDTO,
)
from src.models.user_model import User
from src.dependencies.auth import get_current_user
from src.exceptions import (
    UserAlreadyExistsException,
    UserNotFoundException,
    UserBlockedException,
    InvalidRegistrationDataException,
)

router = APIRouter(prefix="/auth", tags=["Auth"])


# ------------------------------
# Register
# ------------------------------
@router.post(
    "/register", response_model=RegisterResponseDTO, status_code=status.HTTP_201_CREATED
)
async def register(
    data: RegisterRequestDTO, service: AuthService = Depends(get_auth_service)
):
    try:
        return await service.register(data)
    except UserAlreadyExistsException as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))
    except InvalidRegistrationDataException as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))


# ------------------------------
# Login
# ------------------------------
@router.post("/login", response_model=LoginResponseDTO)
async def login(
    data: LoginRequestDTO,
    coockie_response: Response,
    service: AuthService = Depends(get_auth_service),
):
    try:
        response, token = await service.login(data)
    except UserNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(error))
    except UserBlockedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))

    coockie_response.set_cookie(
        key="access_token", value=token, httponly=True, secure=True, samesite="lax"
    )
    return response


# ------------------------------
# Logout
# ------------------------------
@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    current_user: User = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
):
    await service.logout(current_user.id)
    return {"success": True}
