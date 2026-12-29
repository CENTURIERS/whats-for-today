import os
from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, select

from database import SessionLocal
from imports.themealdb import SEED_USER_EMAIL
from main import app
from models import Category, Rating, Recipe, User

client = TestClient(app)


@pytest.fixture
def recipe_id():
    if not os.getenv("DATABASE_URL"):
        pytest.skip("Ustaw DATABASE_URL")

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

        cat = db.scalar(select(Category).where(Category.name == "Obiad"))
        if cat is None:
            cat = Category(name="Obiad")
            db.add(cat)
            db.flush()

        recipe = Recipe(
            name="Do ocen test",
            category_id=cat.id,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )
        db.add(recipe)
        db.commit()
        db.refresh(recipe)
        rid = recipe.id
        yield rid

        db.execute(delete(Rating).where(Rating.recipe_id == rid))
        db.execute(delete(Recipe).where(Recipe.id == rid))
        db.commit()
    finally:
        db.close()


def _rating_number(rid: int) -> float | None:
    db = SessionLocal()
    try:
        r = db.get(Recipe, rid)
        return r.rating_number if r else None
    finally:
        db.close()


def test_srednia_po_dodaniu_edycji_usunieciu(recipe_id):
    rid = recipe_id

    res = client.post(f"/recipes/{rid}/ratings", json={"rating": 4})
    assert res.status_code == 200
    assert res.json()["rating_number"] == 4.0
    rating_id = None
    db = SessionLocal()
    try:
        row = db.scalar(select(Rating).where(Rating.recipe_id == rid))
        rating_id = row.id if row else None
    finally:
        db.close()
    assert rating_id is not None

    assert client.post(f"/recipes/{rid}/ratings", json={"rating": 2}).status_code == 409

    res = client.patch(
        f"/recipes/{rid}/ratings/{rating_id}",
        json={"rating": 5},
    )
    assert res.status_code == 200
    assert _rating_number(rid) == 5.0

    res = client.delete(f"/recipes/{rid}/ratings/{rating_id}")
    assert res.status_code == 200
    assert res.json()["rating_number"] is None

    res = client.post(f"/recipes/{rid}/ratings", json={"rating": 3})
    assert res.status_code == 200
    assert res.json()["rating_number"] == 3.0


def test_payload_poza_zakresem_1_5(recipe_id):
    assert client.post(f"/recipes/{recipe_id}/ratings", json={"rating": 0}).status_code == 422
    assert client.post(f"/recipes/{recipe_id}/ratings", json={"rating": 6}).status_code == 422