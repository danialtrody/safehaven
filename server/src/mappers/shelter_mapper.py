from src.models.shelter_model import Shelter


def shelter_to_dict(shelter: Shelter) -> dict:
    return {
        "id": str(shelter.id),
        "name": shelter.name,
        "address": {
            "street": shelter.street,
            "city": shelter.city,
            "zip_code": shelter.zip_code,
        },
        "latitude": shelter.latitude,
        "longitude": shelter.longitude,
        "max_capacity": shelter.max_capacity,
        "status": shelter.status,
        "is_wheelchair_accessible": shelter.is_wheelchair_accessible,
        "contact_phone": shelter.contact_phone,
        "pet_friendly": shelter.pet_friendly,
        "opening_hours": shelter.opening_hours,
    }
