from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from dependencies import get_db
from models import Recipe, RecipeIngredient
from pantry.rank import PrzepisSkladniki, rankuj_spiżarnie
from pantry.schemas import PantryRankItem, PantryRankRequest, PantryRankResponse

router = APIRouter(prefix="/pantry", tags=["pantry"])


@router.post("/rank", response_model=PantryRankResponse)
def rank_recipes(body: PantryRankRequest, db: Session = Depends(get_db)):
    przepisy_db = db.scalars(
        select(Recipe)
        .where(Recipe.deleted_at.is_(None))
        .options(
            selectinload(Recipe.recipe_ingredients).selectinload(
                RecipeIngredient.ingredient
            )
        )
    ).unique().all()

    do_rankingu: list[PrzepisSkladniki] = []
    for p in przepisy_db:
        nazwy = []
        for ri in p.recipe_ingredients:
            if ri.ingredient and ri.ingredient.name:
                nazwy.append(ri.ingredient.name)
        do_rankingu.append(
            PrzepisSkladniki(
                recipe_id=p.id,
                name=p.name or "",
                ingredient_names=nazwy,
            )
        )

    wyniki = rankuj_spiżarnie(body.ingredients, do_rankingu)
    items = [
        PantryRankItem(
            recipe_id=w.recipe_id,
            name=w.name,
            coverage=w.coverage,
            have_count=w.have_count,
            need_count=w.need_count,
            missing=w.missing,
        )
        for w in wyniki
    ]
    return PantryRankResponse(items=items)