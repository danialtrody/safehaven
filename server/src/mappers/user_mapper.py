from src.models.user_model import User


def user_to_dict(user: User) -> dict:
    return {
        "id": user.id,
        "full_name": user.full_name,
        "phone_number": user.phone_number,
        "role": user.role,
        "no_show_count": user.no_show_count,
        "is_blocked": user.is_blocked,
    }