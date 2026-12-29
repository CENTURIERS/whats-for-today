import math

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from dependencies import get_db
from models import Recipe, RecipeIngredient, RecipeTag
from recipes.schemas import (
    CategoryBrief,
    PaginatedRecipes,
    RecipeDetail,
    RecipeIngredientLine,
    RecipeListItem,
    RecipeStepLine,
    TagBrief,
)

router = APIRouter(prefix="/recipes", tags=["recipes"])


def zbierz_tagi(przepis: Recipe):
    tagi = []
    for rt in przepis.recipe_tags:
        if rt.tag:
            tagi.append(TagBrief.model_validate(rt.tag))
    return tagi


@router.get("", response_model=PaginatedRecipes)
def list_recipes(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    aktywne = Recipe.deleted_at.is_(None)
    total = db.scalar(select(func.count(Recipe.id)).where(aktywne)) or 0
    pages = max(1, math.ceil(total / page_size)) if total else 1

    przepisy = db.scalars(
        select(Recipe)
        .where(aktywne)
        .options(
            selectinload(Recipe.category),
            selectinload(Recipe.recipe_tags).selectinload(RecipeTag.tag),
        )
        .order_by(Recipe.id)
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).unique().all()

    items = []
    for p in przepisy:
        items.append(
            RecipeListItem(
                id=p.id,
                name=p.name,
                description=p.description,
                estimated_time=p.estimated_time,
                portions=p.portions,
                category=CategoryBrief.model_validate(p.category),
                tags=zbierz_tagi(p),
            )
        )

    return PaginatedRecipes(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get("/{recipe_id}", response_model=RecipeDetail)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    przepis = db.scalars(
        select(Recipe)
        .where(Recipe.id == recipe_id, Recipe.deleted_at.is_(None))
        .options(
            selectinload(Recipe.category),
            selectinload(Recipe.steps),
            selectinload(Recipe.recipe_ingredients).selectinload(
                RecipeIngredient.ingredient
            ),
            selectinload(Recipe.recipe_tags).selectinload(RecipeTag.tag),
        )
    ).unique().one_or_none()

    if przepis is None:
        raise HTTPException(status_code=404, detail="Nie ma takiego przepisu")

    skladniki = []
    for ri in przepis.recipe_ingredients:
        nazwa = ri.ingredient.name if ri.ingredient else None
        skladniki.append(
            RecipeIngredientLine(
                name=nazwa,
                amount=ri.amount,
                unit=ri.unit,
                raw_measure=ri.raw_measure,
            )
        )

    kroki = []
    for k in sorted(przepis.steps, key=lambda s: s.step_number or 0):
        kroki.append(
            RecipeStepLine(step_number=k.step_number, instructions=k.instructions)
        )

    return RecipeDetail(
        id=przepis.id,
        name=przepis.name,
        description=przepis.description,
        introduction=przepis.introduction,
        summary=przepis.summary,
        estimated_time=przepis.estimated_time,
        portions=przepis.portions,
        rating_number=przepis.rating_number,
        photo_url=przepis.photo_url,
        category=CategoryBrief.model_validate(przepis.category),
        tags=zbierz_tagi(przepis),
        ingredients=skladniki,
        steps=kroki,
    )