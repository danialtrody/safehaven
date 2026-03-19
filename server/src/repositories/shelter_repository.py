from src.repositories.base_repository import BaseRepository
from src.models.shelter_model import Shelter
from functools import lru_cache

class ShelterRepository(BaseRepository[Shelter]):
    def __init__(self):
        super().__init__(Shelter)
        
    
@lru_cache
def get_shelter_repository() -> ShelterRepository:
    return ShelterRepository()