from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from dependencies import get_db
from imports.themealdb import import_recipe
from mealdb import MealDBClient, MealDBError, MealDBNotFound

router = APIRouter(prefix="/imports", tags=["imports"])


class ImportRecipeResponse(BaseModel):
    recipe_id: int
    created: bool
    source: str
    external_id: str


@router.post("/themealdb/{meal_id}", response_model=ImportRecipeResponse)
async def import_from_themealdb(meal_id: str, db: Session = Depends(get_db)):
    try:
        async with MealDBClient() as api:
            meal = await api.get_meal_by_id(meal_id)
    except MealDBNotFound:
        raise HTTPException(status_code=404, detail="Nie ma takiego posiłku w TheMealDB")
    except MealDBError as e:
        raise HTTPException(status_code=502, detail=str(e))

    try:
        recipe, created = import_recipe(db, meal)
        db.commit()
    except RuntimeError as e:
        db.rollback()
        raise HTTPException(status_code=503, detail=str(e))
    except Exception:
        db.rollback()
        raise

    return ImportRecipeResponse(
        recipe_id=recipe.id,
        created=created,
        source="themealdb",
        external_id=meal.id,
    )