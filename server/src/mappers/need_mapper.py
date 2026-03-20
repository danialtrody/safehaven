from src.models.need_model import Need


def need_to_dict(need: Need) -> dict:
    return {
        "id": need.id,
        "title": need.title,
        "description": need.description,
        "category": need.category,
        # "category_id": need.category_id,
        "quantity_needed": need.quantity_needed,
        "quantity_pledged": need.quantity_pledged,
        "current_quantity": need.current_quantity,
        "priority": need.priority,
    }
