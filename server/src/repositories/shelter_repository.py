from src.repositories.base_repository import BaseRepository
from src.models.shelter_model import Shelter


class ShelterRepository(BaseRepository[Shelter]):
    def __init__(self):
        super().__init__(Shelter)