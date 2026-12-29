from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RatingCreate(BaseModel):
    rating: int = Field(ge=1, le=5)


class RatingUpdate(BaseModel):
    rating: int = Field(ge=1, le=5)


class RatingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    rating: int
    recipe_id: int
    user_id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None
    deleted_at: datetime | None = None


class RecipeRatingSummary(BaseModel):
    recipe_id: int
    rating_number: float | None