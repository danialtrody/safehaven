"""
Map domain exceptions to HTTP responses (replaces per-router try/except).

Route-specific behavior is preserved for the same exception type where routers
previously differed (e.g. login vs block vs pledge).
"""

import http
import re
from typing import Callable

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from src.exceptions import (
    CategoryAlreadyExistsException,
    CategoryNotFoundException,
    CitizenBlockedAtShelterException,
    InvalidPledgeStatusTransitionException,
    InvalidRegistrationDataException,
    NeedAlreadyExistsException,
    NeedFullyPledgedException,
    NeedHasPledgesException,
    NeedNotFoundException,
    PermissionDeniedException,
    PledgeNotFoundException,
    PledgePendingAlreadyExistsException,
    ShelterNotFoundException,
    UserAlreadyExistsException,
    UserNotFoundException,
)

_USERS_BLOCK_PATH = re.compile(r"^/users/[^/]+/block$")


def _is_users_block_path(path: str) -> bool:
    return bool(_USERS_BLOCK_PATH.match(path.rstrip("/") or "/"))


def _is_auth_login(request: Request) -> bool:
    return (
        request.method == "POST"
        and (request.url.path.rstrip("/") or "/") == "/auth/login"
    )


def _detail(exc: BaseException) -> str:
    return str(exc)


def register_domain_exception_handlers(app: FastAPI) -> None:
    async def user_already_exists_handler(
        _request: Request, exc: UserAlreadyExistsException
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": _detail(exc)},
        )

    async def invalid_registration_handler(
        _request: Request, exc: InvalidRegistrationDataException
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": _detail(exc)},
        )

    async def category_already_exists_handler(
        _request: Request, exc: CategoryAlreadyExistsException
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": _detail(exc)},
        )

    async def user_not_found_handler(
        request: Request, exc: UserNotFoundException
    ) -> JSONResponse:
        if _is_auth_login(request):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Invalid credentials"},
            )
        if _is_users_block_path(request.url.path):
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={"detail": "Access denied"},
            )
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": _detail(exc)},
        )

    async def permission_denied_handler(
        request: Request, exc: PermissionDeniedException
    ) -> JSONResponse:
        if _is_users_block_path(request.url.path):
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content={"detail": "Access denied"},
            )
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"detail": _detail(exc)},
        )

    async def shelter_not_found_handler(
        request: Request, exc: ShelterNotFoundException
    ) -> JSONResponse:
        if _is_users_block_path(request.url.path):
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content={"detail": http.HTTPStatus.NOT_FOUND.phrase},
            )
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": _detail(exc)},
        )

    def simple_handler(
        http_status: int,
    ) -> Callable[[Request, BaseException], JSONResponse]:
        async def handler(_request: Request, exc: BaseException) -> JSONResponse:
            return JSONResponse(
                status_code=http_status,
                content={"detail": _detail(exc)},
            )

        return handler

    async def citizen_blocked_handler(
        _request: Request, _exc: CitizenBlockedAtShelterException
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"detail": "You are blocked at this shelter."},
        )

    app.add_exception_handler(UserAlreadyExistsException, user_already_exists_handler)
    app.add_exception_handler(
        InvalidRegistrationDataException, invalid_registration_handler
    )
    app.add_exception_handler(
        CategoryAlreadyExistsException, category_already_exists_handler
    )
    app.add_exception_handler(UserNotFoundException, user_not_found_handler)
    app.add_exception_handler(PermissionDeniedException, permission_denied_handler)
    app.add_exception_handler(ShelterNotFoundException, shelter_not_found_handler)
    app.add_exception_handler(
        CategoryNotFoundException,
        simple_handler(status.HTTP_404_NOT_FOUND),
    )
    app.add_exception_handler(
        NeedNotFoundException,
        simple_handler(status.HTTP_404_NOT_FOUND),
    )
    app.add_exception_handler(
        NeedAlreadyExistsException,
        simple_handler(status.HTTP_409_CONFLICT),
    )
    app.add_exception_handler(
        NeedHasPledgesException,
        simple_handler(status.HTTP_409_CONFLICT),
    )
    app.add_exception_handler(
        NeedFullyPledgedException,
        simple_handler(status.HTTP_409_CONFLICT),
    )
    app.add_exception_handler(
        PledgeNotFoundException,
        simple_handler(status.HTTP_404_NOT_FOUND),
    )
    app.add_exception_handler(
        PledgePendingAlreadyExistsException,
        simple_handler(status.HTTP_409_CONFLICT),
    )
    app.add_exception_handler(CitizenBlockedAtShelterException, citizen_blocked_handler)
    app.add_exception_handler(
        InvalidPledgeStatusTransitionException,
        simple_handler(status.HTTP_422_UNPROCESSABLE_CONTENT),
    )
