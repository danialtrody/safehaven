from functools import lru_cache

from src.repositories.base_repository import BaseRepository
from src.models.pledge_model import Pledge


class PledgeRepository(BaseRepository[Pledge]):
    def __init__(self):
        super().__init__(Pledge)


@lru_cache
def get_pledge_repository() -> PledgeRepository:
    return PledgeRepository()
