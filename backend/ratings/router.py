from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from dependencies import get_db
from imports.themealdb import get_seed_user
from models import Rating, Recipe
from ratings.schemas import RatingCreate, RatingOut, RatingUpdate, RecipeRatingSummary
from ratings.service import przelicz_rating_number

router = APIRouter(tags=["ratings"])


def _przepis_aktywny(db: Session, recipe_id: int) -> Recipe:
    przepis = db.scalar(
        select(Recipe).where(Recipe.id == recipe_id, Recipe.deleted_at.is_(None))
    )
    if przepis is None:
        raise HTTPException(status_code=404, detail="Nie ma takiego przepisu")
    return przepis


def _ocena_seed_usera(db: Session, recipe_id: int, user_id: int) -> Rating | None:
    return db.scalar(
        select(Rating).where(
            Rating.recipe_id == recipe_id,
            Rating.user_id == user_id,
        )
    )


def _ocena_po_id(db: Session, recipe_id: int, rating_id: int) -> Rating:
    row = db.scalar(
        select(Rating).where(
            Rating.id == rating_id,
            Rating.recipe_id == recipe_id,
            Rating.deleted_at.is_(None),
        )
    )
    if row is None:
        raise HTTPException(status_code=404, detail="Nie ma takiej oceny")
    return row


@router.post("/recipes/{recipe_id}/ratings", response_model=RecipeRatingSummary)
def dodaj_ocene(
    recipe_id: int,
    body: RatingCreate,
    db: Session = Depends(get_db),
):
    try:
        user = get_seed_user(db)
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

    _przepis_aktywny(db, recipe_id)
    istnieje = _ocena_seed_usera(db, recipe_id, user.id)

    teraz = datetime.now()
    if istnieje is not None and istnieje.deleted_at is None:
        raise HTTPException(status_code=409, detail="Ocena już istnieje — użyj PATCH")

    if istnieje is not None and istnieje.deleted_at is not None:
        istnieje.rating = body.rating
        istnieje.deleted_at = None
        istnieje.updated_at = teraz
        ocena = istnieje
    else:
        ocena = Rating(
            rating=body.rating,
            user_id=user.id,
            recipe_id=recipe_id,
            created_at=teraz,
            updated_at=teraz,
        )
        db.add(ocena)

    db.flush()
    przelicz_rating_number(db, recipe_id)
    db.commit()

    przepis = db.get(Recipe, recipe_id)
    return RecipeRatingSummary(
        recipe_id=recipe_id,
        rating_number=przepis.rating_number if przepis else None,
    )


@router.patch(
    "/recipes/{recipe_id}/ratings/{rating_id}",
    response_model=RatingOut,
)
def edytuj_ocene(
    recipe_id: int,
    rating_id: int,
    body: RatingUpdate,
    db: Session = Depends(get_db),
):
    try:
        user = get_seed_user(db)
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

    _przepis_aktywny(db, recipe_id)
    ocena = _ocena_po_id(db, recipe_id, rating_id)
    if ocena.user_id != user.id:
        raise HTTPException(status_code=403, detail="To nie twoja ocena")

    ocena.rating = body.rating
    ocena.updated_at = datetime.now()
    db.flush()
    przelicz_rating_number(db, recipe_id)
    db.commit()
    db.refresh(ocena)
    return ocena


@router.delete("/recipes/{recipe_id}/ratings/{rating_id}", response_model=RecipeRatingSummary)
def usun_ocene(
    recipe_id: int,
    rating_id: int,
    db: Session = Depends(get_db),
):
    try:
        user = get_seed_user(db)
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

    _przepis_aktywny(db, recipe_id)
    ocena = _ocena_po_id(db, recipe_id, rating_id)
    if ocena.user_id != user.id:
        raise HTTPException(status_code=403, detail="To nie twoja ocena")

    ocena.deleted_at = datetime.now()
    ocena.updated_at = datetime.now()
    db.flush()
    przelicz_rating_number(db, recipe_id)
    db.commit()

    przepis = db.get(Recipe, recipe_id)
    return RecipeRatingSummary(
        recipe_id=recipe_id,
        rating_number=przepis.rating_number if przepis else None,
    )