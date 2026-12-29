from pydantic import BaseModel, ConfigDict, Field


class CategoryBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str | None


class TagBrief(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    name: str | None
    emoji: str | None
    color: str | None


class RecipeListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str | None
    description: str | None
    estimated_time: int | None
    portions: int | None
    category: CategoryBrief
    tags: list[TagBrief] = Field(default_factory=list)


class RecipeIngredientLine(BaseModel):
    name: str | None
    amount: float | None
    unit: str | None
    raw_measure: str | None = None


class RecipeStepLine(BaseModel):
    step_number: int | None
    instructions: str | None


class RecipeDetail(RecipeListItem):
    introduction: str | None = None
    summary: str | None = None
    rating_number: float | None = None
    photo_url: str | None = None
    ingredients: list[RecipeIngredientLine] = Field(default_factory=list)
    steps: list[RecipeStepLine] = Field(default_factory=list)


class PaginatedRecipes(BaseModel):
    items: list[RecipeListItem]
    total: int
    page: int
    page_size: int
    pages: int