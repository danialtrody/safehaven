from functools import lru_cache
from src.repositories.base_repository import BaseRepository
from src.models.need_model import Need


class NeedRepository(BaseRepository[Need]):
    def __init__(self):
        super().__init__(Need)


@lru_cache
def get_need_repository() -> NeedRepository:
    return NeedRepository()
