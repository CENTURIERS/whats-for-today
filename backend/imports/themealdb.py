from __future__ import annotations

import re
from datetime import datetime

from sqlalchemy import delete, select

from mealdb.measures import parse_measure
from mealdb.schemas import MealDetail
from models import (
    Category,
    Ingredient,
    Recipe,
    RecipeIngredient,
    RecipeStep,
    RecipeTag,
    Tag,
    User,
)

SOURCE = "themealdb"
SEED_USER_EMAIL = "seed@whats-for-today.local"

# TheMealDB (EN) → kategorie z seeda (PL)
CATEGORY_EN_PL: dict[str, str] = {
    "Breakfast": "Śniadanie",
    "Dessert": "Deser",
    "Starter": "Przekąska",
    "Side": "Przekąska",
    "Miscellaneous": "Przekąska",
}
CATEGORY_FALLBACK_PL = "Obiad"


def nazwa_kategorii_pl(z_api: str | None) -> str:
    if not z_api or not z_api.strip():
        return CATEGORY_FALLBACK_PL
    return CATEGORY_EN_PL.get(z_api.strip(), CATEGORY_FALLBACK_PL)


def tagi_z_api(tagi: str | None) -> list[str]:
    if not tagi:
        return []
    return [t.strip() for t in tagi.split(",") if t.strip()]


def instructions_na_kroki(tekst: str | None) -> list[str]:
    if not tekst or not tekst.strip():
        return []
    return [p.strip() for p in re.split(r"\r?\n+", tekst.strip()) if p.strip()]


def get_seed_user(session):
    user = session.scalar(select(User).where(User.email == SEED_USER_EMAIL))
    if user is None:
        raise RuntimeError(
            f"Brak użytkownika seed ({SEED_USER_EMAIL}). Uruchom: python -m seed.run"
        )
    return user


def get_or_create_category(session, name_pl: str) -> Category:
    row = session.scalar(select(Category).where(Category.name == name_pl))
    if row:
        return row
    row = Category(name=name_pl)
    session.add(row)
    session.flush()
    return row


def get_or_create_tag(session, name: str) -> Tag:
    row = session.scalar(select(Tag).where(Tag.name == name))
    if row:
        return row
    row = Tag(name=name)
    session.add(row)
    session.flush()
    return row


def get_or_create_ingredient(session, name: str) -> Ingredient:
    row = session.scalar(select(Ingredient).where(Ingredient.name == name))
    if row:
        return row
    row = Ingredient(name=name)
    session.add(row)
    session.flush()
    return row


def find_imported_recipe(session, external_id: str) -> Recipe | None:
    return session.scalar(
        select(Recipe).where(
            Recipe.source == SOURCE,
            Recipe.external_id == external_id,
            Recipe.deleted_at.is_(None),
        )
    )


def _wyczysc_dzieci(session, recipe_id: int) -> None:
    session.execute(delete(RecipeStep).where(RecipeStep.recipe_id == recipe_id))
    session.execute(
        delete(RecipeIngredient).where(RecipeIngredient.recipe_id == recipe_id)
    )
    session.execute(delete(RecipeTag).where(RecipeTag.recipe_id == recipe_id))


def _uzupelnij_dzieci(session, recipe: Recipe, meal: MealDetail) -> None:
    for nr, text in enumerate(instructions_na_kroki(meal.instructions), start=1):
        session.add(
            RecipeStep(recipe_id=recipe.id, step_number=nr, instructions=text)
        )

    for skladnik in meal.ingredients:
        ing = get_or_create_ingredient(session, skladnik.name)
        parsed = parse_measure(skladnik.measure)
        session.add(
            RecipeIngredient(
                recipe_id=recipe.id,
                ingredient_id=ing.id,
                raw_measure=parsed.raw_measure,
                amount=parsed.amount,
                unit=parsed.unit,
            )
        )

    for tag_name in tagi_z_api(meal.tags):
        tag = get_or_create_tag(session, tag_name)
        session.add(RecipeTag(recipe_id=recipe.id, tag_id=tag.id))


def _ustaw_pola_recipe(recipe: Recipe, meal: MealDetail, user_id: int, category_id: int):
    recipe.user_id = user_id
    recipe.source = SOURCE
    recipe.external_id = meal.id
    recipe.name = meal.name
    recipe.description = meal.instructions
    recipe.introduction = None
    recipe.summary = None
    recipe.estimated_time = None
    recipe.portions = None
    recipe.category_id = category_id
    recipe.photo_url = meal.thumbnail
    recipe.updated_at = datetime.now()
    if recipe.created_at is None:
        recipe.created_at = datetime.now()


def import_recipe(session, meal: MealDetail) -> tuple[Recipe, bool]:
    """Idempotentny import. Zwraca (przepis, created). created=False = update po external_id."""
    user = get_seed_user(session)
    category = get_or_create_category(session, nazwa_kategorii_pl(meal.category))

    existing = find_imported_recipe(session, meal.id)
    if existing:
        _wyczysc_dzieci(session, existing.id)
        _ustaw_pola_recipe(existing, meal, user.id, category.id)
        _uzupelnij_dzieci(session, existing, meal)
        return existing, False

    recipe = Recipe()
    _ustaw_pola_recipe(recipe, meal, user.id, category.id)
    session.add(recipe)
    session.flush()
    _uzupelnij_dzieci(session, recipe, meal)
    return recipe, True