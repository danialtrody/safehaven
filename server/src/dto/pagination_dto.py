from pydantic import BaseModel


class PaginatedListDTO(BaseModel):
    """Shared pagination envelope: page, limit, total."""

    page: int
    limit: int
    total: int
