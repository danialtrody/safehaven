"""Shared domain guard helpers for services (shelter / need / user / pledge lookups)."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.exceptions import (
    NeedNotFoundException,
    PermissionDeniedException,
    PledgeNotFoundException,
    ShelterNotFoundException,
    UserNotFoundException,
)
from src.models.need_model import Need
from src.models.pledge_model import Pledge
from src.models.shelter_model import Shelter
from src.models.user_model import User
from src.repositories.need_repository import NeedRepository
from src.repositories.pledge_repository import PledgeRepository
from src.repositories.shelter_repository import ShelterRepository
from src.repositories.user_repository import UserRepository


async def get_shelter_or_raise(
    session: AsyncSession,
    shelter_repo: ShelterRepository,
    shelter_id: UUID,
) -> Shelter:
    shelter = await shelter_repo.get_by_id(session, shelter_id)
    if shelter is None:
        raise ShelterNotFoundException()
    return shelter


def ensure_manager_owns_shelter(
    shelter: Shelter,
    manager_id: UUID,
    message: str,
) -> None:
    if shelter.manager_id != str(manager_id):
        raise PermissionDeniedException(message)


async def get_need_in_shelter_or_raise(
    session: AsyncSession,
    need_repo: NeedRepository,
    shelter_id: UUID,
    need_id: UUID,
    *,
    for_update: bool = False,
) -> Need:
    if for_update:
        need = await need_repo.get_by_id_for_update(session, need_id)
    else:
        need = await need_repo.get_by_id(session, need_id)
    if need is None or need.shelter_id != str(shelter_id):
        raise NeedNotFoundException()
    return need


async def get_user_or_raise(
    session: AsyncSession,
    user_repo: UserRepository,
    user_id: UUID,
) -> User:
    user = await user_repo.get_by_id(session, user_id)
    if user is None:
        raise UserNotFoundException()
    return user


async def get_pledge_for_need_or_raise(
    session: AsyncSession,
    pledge_repo: PledgeRepository,
    pledge_id: UUID,
    need_id: UUID,
) -> Pledge:
    pledge = await pledge_repo.get_pledge_for_need(session, pledge_id, need_id)
    if pledge is None:
        raise PledgeNotFoundException()
    return pledge
