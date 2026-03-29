"""Shared pagination query parameters for list endpoints."""

from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Query


@dataclass(frozen=True, slots=True)
class Pagination:
    page: int
    limit: int


async def get_pagination(
    page: int = Query(default=1, ge=1, description="Page number (1-based)."),
    limit: int = Query(
        default=20, ge=1, le=100, description="Maximum items per page."
    ),
) -> Pagination:
    return Pagination(page=page, limit=limit)


PaginationDep = Annotated[Pagination, Depends(get_pagination)]
