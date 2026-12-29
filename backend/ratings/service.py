from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models import Rating, Recipe


def przelicz_rating_number(session: Session, recipe_id: int) -> None:
    srednia = session.scalar(
        select(func.avg(Rating.rating)).where(
            Rating.recipe_id == recipe_id,
            Rating.deleted_at.is_(None),
        )
    )
    recipe = session.get(Recipe, recipe_id)
    if recipe is None:
        return
    recipe.rating_number = float(srednia) if srednia is not None else None