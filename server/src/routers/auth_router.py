from fastapi import APIRouter, Depends, Response, status

from src.services.auth_service import get_auth_service, AuthService
from src.dto.auth_dto import (
    RegisterRequestDTO,
    RegisterResponseDTO,
    LoginRequestDTO,
    LoginResponseDTO,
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
    return await service.register(data)


# ------------------------------
# Login
# ------------------------------
@router.post("/login", response_model=LoginResponseDTO)
async def login(
    data: LoginRequestDTO,
    cookie_response: Response,
    service: AuthService = Depends(get_auth_service),
):
    response, token = await service.login(data)

    cookie_response.set_cookie(
        key="access_token", value=token, httponly=True, secure=False, samesite="lax"
    )
    return response


# ------------------------------
# Logout
# ------------------------------
@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    response: Response):
    
    response.delete_cookie(key="access_token")
    return {"success": True}
