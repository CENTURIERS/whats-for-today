from pydantic import BaseModel, Field


class PantryRankRequest(BaseModel):
    ingredients: list[str] = Field(min_length=1)


class PantryRankItem(BaseModel):
    recipe_id: int
    name: str
    coverage: float
    have_count: int
    need_count: int
    missing: list[str]


class PantryRankResponse(BaseModel):
    items: list[PantryRankItem]