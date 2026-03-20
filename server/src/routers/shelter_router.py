from uuid import UUID
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from src.services.shelter_service import ShelterService, get_shelter_service
from src.dto.shelter_dto import CreateShelterRequestDTO, UpdateShelterRequestDTO, ShelterResponseDTO, SheltersListResponseDTO
from src.models.shelter_model import ShelterStatus
from src.dependencies.auth import get_current_user
from src.exceptions import PermissionDeniedException, ShelterNotFoundException

router = APIRouter(prefix="/shelters", tags=["Shelters"])


# ------------------------------
# GET /shelters — Public
# ------------------------------
@router.get("", response_model=SheltersListResponseDTO)
async def get_shelters(
    city: Optional[str] = Query(default=None),
    shelter_status: Optional[ShelterStatus] = Query(default=None, alias="status"),
    wheelchair: Optional[bool] = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    service: ShelterService = Depends(get_shelter_service),
):
    return await service.get_shelters(city=city, status=shelter_status, wheelchair=wheelchair, page=page, limit=limit)


# ------------------------------
# GET /shelters/{shelter_id} — Public
# ------------------------------
@router.get("/{shelter_id}", response_model=ShelterResponseDTO)
async def get_shelter(
    shelter_id: UUID,
    service: ShelterService = Depends(get_shelter_service),
):
    try:
        return await service.get_shelter_by_id(shelter_id)
    except ShelterNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))


# ------------------------------
# POST /shelters — MANAGER only
# ------------------------------
@router.post("", response_model=ShelterResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_shelter(
    data: CreateShelterRequestDTO,
    current_user_id: UUID = Depends(get_current_user),
    service: ShelterService = Depends(get_shelter_service),
):
    try:
        return await service.create_shelter(data, current_user_id)
    except PermissionDeniedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))


# ------------------------------
# PATCH /shelters/{shelter_id} — MANAGER only
# ------------------------------
@router.patch("/{shelter_id}", response_model=ShelterResponseDTO)
async def update_shelter(
    shelter_id: UUID,
    data: UpdateShelterRequestDTO,
    current_user_id: UUID = Depends(get_current_user),
    service: ShelterService = Depends(get_shelter_service),
):
    try:
        return await service.update_shelter(shelter_id, data, current_user_id)
    except PermissionDeniedException as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))
    except ShelterNotFoundException as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))
