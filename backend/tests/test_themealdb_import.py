import os
from datetime import datetime

import pytest
from sqlalchemy import delete, func, select

from database import SessionLocal
from imports.themealdb import SEED_USER_EMAIL, SOURCE, import_recipe
from mealdb.schemas import MealDetail, MealIngredient
from models import (
    Category,
    Recipe,
    RecipeIngredient,
    RecipeStep,
    RecipeTag,
    User,
)

TEST_EXTERNAL_ID = "pytest-import-001"
TEST_EXTERNAL_ID_2 = "pytest-import-002"


@pytest.fixture
def session():
    if not os.getenv("DATABASE_URL"):
        pytest.skip("Ustaw DATABASE_URL (CI / docker compose)")

    db = SessionLocal()
    try:
        user = db.scalar(select(User).where(User.email == SEED_USER_EMAIL))
        if user is None:
            db.add(
                User(
                    email=SEED_USER_EMAIL,
                    nickname="seed",
                    is_active=True,
                    created_at=datetime.now(),
                    updated_at=datetime.now(),
                )
            )
            db.flush()

        if db.scalar(select(Category).where(Category.name == "Obiad")) is None:
            db.add(Category(name="Obiad"))
            db.flush()

        yield db

        for ext_id in (TEST_EXTERNAL_ID, TEST_EXTERNAL_ID_2):
            rid = db.scalar(
                select(Recipe.id).where(
                    Recipe.source == SOURCE,
                    Recipe.external_id == ext_id,
                )
            )
            if not rid:
                continue
            db.execute(delete(RecipeStep).where(RecipeStep.recipe_id == rid))
            db.execute(
                delete(RecipeIngredient).where(RecipeIngredient.recipe_id == rid)
            )
            db.execute(delete(RecipeTag).where(RecipeTag.recipe_id == rid))
            db.execute(delete(Recipe).where(Recipe.id == rid))
        db.commit()
    finally:
        db.close()


def przyklad_meal() -> MealDetail:
    return MealDetail.model_validate(
        {
            "idMeal": TEST_EXTERNAL_ID,
            "strMeal": "Test import",
            "strCategory": "Vegetarian",
            "strArea": "Italian",
            "strMealThumb": "https://example.com/img.jpg",
            "strInstructions": "Krok pierwszy.\r\nKrok drugi.",
            "strTags": "Pasta,Curry",
            "ingredients": [
                MealIngredient(name="penne rigate", measure="1/2 cup"),
                MealIngredient(name="salt to taste line", measure="to taste"),
            ],
        }
    )


def test_import_idempotentny(session):
    meal = przyklad_meal()

    r1, created1 = import_recipe(session, meal)
    session.commit()
    assert created1 is True
    assert r1.category_id is not None

    kroki = session.scalars(
        select(RecipeStep).where(RecipeStep.recipe_id == r1.id)
    ).all()
    assert len(kroki) == 2

    r2, created2 = import_recipe(session, meal)
    session.commit()
    assert created2 is False
    assert r2.id == r1.id

    count = session.scalar(
        select(func.count(Recipe.id)).where(
            Recipe.source == SOURCE,
            Recipe.external_id == TEST_EXTERNAL_ID,
        )
    )
    assert count == 1


def test_puste_tagi_i_fallback_kategorii(session):
    meal = MealDetail.model_validate(
        {
            "idMeal": TEST_EXTERNAL_ID_2,
            "strMeal": "Test import 2",
            "strCategory": "UnknownXYZ",
            "strInstructions": "Jeden krok.",
            "strTags": None,
            "ingredients": [MealIngredient(name="woda", measure="1 cup")],
        }
    )

    recipe, created = import_recipe(session, meal)
    session.commit()
    assert created is True

    kategoria = session.scalar(select(Category).where(Category.id == recipe.category_id))
    assert kategoria and kategoria.name == "Obiad"

    tag_count = session.scalar(
        select(func.count(RecipeTag.recipe_id)).where(RecipeTag.recipe_id == recipe.id)
    )
    assert tag_count == 0

    session.execute(delete(RecipeStep).where(RecipeStep.recipe_id == recipe.id))
    session.execute(
        delete(RecipeIngredient).where(RecipeIngredient.recipe_id == recipe.id)
    )
    session.execute(delete(Recipe).where(Recipe.id == recipe.id))
    session.commit()