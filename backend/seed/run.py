"""Idempotentny seed: kategorie, tagi, składniki i 20 przepisów z seed/data.json."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_session_factory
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

DATA_PATH = Path(__file__).with_name("data.json")
EXPECTED_RECIPES = 20


def _now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def load_data() -> dict:
    with DATA_PATH.open(encoding="utf-8") as f:
        data = json.load(f)
    recipes = data.get("recipes", [])
    if len(recipes) != EXPECTED_RECIPES:
        raise ValueError(
            f"Oczekiwano {EXPECTED_RECIPES} przepisów w data.json, jest {len(recipes)}"
        )
    return data


def get_or_create_user(session: Session, payload: dict) -> User:
    email = payload["email"]
    user = session.scalar(select(User).where(User.email == email))
    if user:
        return user
    user = User(
        email=email,
        nickname=payload.get("nickname"),
        firstname=payload.get("firstname"),
        surname=payload.get("surname"),
        is_active=True,
        created_at=_now(),
        updated_at=_now(),
    )
    session.add(user)
    session.flush()
    return user


def get_or_create_category(session: Session, name: str, description: str | None) -> Category:
    row = session.scalar(select(Category).where(Category.name == name))
    if row:
        return row
    row = Category(name=name, description=description)
    session.add(row)
    session.flush()
    return row


def get_or_create_tag(session: Session, payload: dict) -> Tag:
    name = payload["name"]
    row = session.scalar(select(Tag).where(Tag.name == name))
    if row:
        return row
    row = Tag(
        name=name,
        description=payload.get("description"),
        color=payload.get("color"),
        emoji=payload.get("emoji"),
    )
    session.add(row)
    session.flush()
    return row


def get_or_create_ingredient(session: Session, payload: dict) -> Ingredient:
    name = payload["name"]
    row = session.scalar(select(Ingredient).where(Ingredient.name == name))
    if row:
        return row
    row = Ingredient(
        name=name,
        type=payload.get("type"),
        origin=payload.get("origin"),
        description=payload.get("description"),
    )
    session.add(row)
    session.flush()
    return row


def recipe_exists(session: Session, name: str) -> bool:
    return (
        session.scalar(select(Recipe.id).where(Recipe.name == name).limit(1)) is not None
    )


def link_recipe_tag(session: Session, recipe_id: int, tag_id: int) -> None:
    exists = session.scalar(
        select(RecipeTag.recipe_id)
        .where(RecipeTag.recipe_id == recipe_id, RecipeTag.tag_id == tag_id)
        .limit(1)
    )
    if exists is not None:
        return
    session.add(RecipeTag(recipe_id=recipe_id, tag_id=tag_id))


def seed_recipe(
    session: Session,
    payload: dict,
    user_id: int,
    categories: dict[str, Category],
    tags: dict[str, Tag],
    ingredients: dict[str, Ingredient],
) -> bool:
    """Zwraca True jeśli utworzono nowy przepis, False jeśli już był (idempotencja)."""
    name = payload["name"]
    if recipe_exists(session, name):
        return False

    category = categories[payload["category"]]
    recipe = Recipe(
        name=name,
        user_id=user_id,
        category_id=category.id,
        description=payload.get("description"),
        introduction=payload.get("introduction"),
        summary=payload.get("summary"),
        estimated_time=payload.get("estimated_time"),
        portions=payload.get("portions", 1),
        created_at=_now(),
        updated_at=_now(),
    )
    session.add(recipe)
    session.flush()

    for n, text in enumerate(payload.get("steps", []), start=1):
        session.add(
            RecipeStep(recipe_id=recipe.id, step_number=n, instructions=text)
        )

    for item in payload.get("ingredients", []):
        ing = ingredients[item["name"]]
        session.add(
            RecipeIngredient(
                recipe_id=recipe.id,
                ingredient_id=ing.id,
                amount=float(item["amount"]),
                unit=item["unit"],
            )
        )

    for tag_name in payload.get("tags", []):
        link_recipe_tag(session, recipe.id, tags[tag_name].id)

    return True


def run_seed() -> None:
    data = load_data()
    SessionLocal = get_session_factory()

    with SessionLocal() as session:
        user = get_or_create_user(session, data["seed_user"])

        categories: dict[str, Category] = {}
        for c in data["categories"]:
            row = get_or_create_category(session, c["name"], c.get("description"))
            categories[c["name"]] = row

        tags: dict[str, Tag] = {}
        for t in data["tags"]:
            row = get_or_create_tag(session, t)
            tags[t["name"]] = row

        ingredients: dict[str, Ingredient] = {}
        for ing in data["ingredients"]:
            row = get_or_create_ingredient(session, ing)
            ingredients[ing["name"]] = row

        created = 0
        skipped = 0
        for recipe_data in data["recipes"]:
            if seed_recipe(
                session, recipe_data, user.id, categories, tags, ingredients
            ):
                created += 1
            else:
                skipped += 1

        session.commit()

    print(
        f"Seed zakończony: utworzono {created} przepisów, "
        f"pominięto (już istnieją) {skipped}."
    )


def main() -> None:
    run_seed()


if __name__ == "__main__":
    main()