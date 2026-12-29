from pydantic import BaseModel, Field, ValidationError

from mealdb.exceptions import MealDBParseError


class MealIngredient(BaseModel):
    name: str
    measure: str = ""


class MealSummary(BaseModel):
    id: str = Field(validation_alias="idMeal")
    name: str = Field(validation_alias="strMeal")
    category: str | None = Field(default=None, validation_alias="strCategory")
    area: str | None = Field(default=None, validation_alias="strArea")
    thumbnail: str | None = Field(default=None, validation_alias="strMealThumb")


class MealDetail(MealSummary):
    instructions: str | None = Field(default=None, validation_alias="strInstructions")
    tags: str | None = Field(default=None, validation_alias="strTags")
    youtube: str | None = Field(default=None, validation_alias="strYoutube")
    ingredients: list[MealIngredient] = Field(default_factory=list)


def _skladniki_z_raw(meal: dict) -> list[MealIngredient]:
    out: list[MealIngredient] = []
    for i in range(1, 21):
        raw_name = meal.get(f"strIngredient{i}")
        if raw_name is None:
            continue
        name = str(raw_name).strip()
        if not name:
            continue
        raw_measure = meal.get(f"strMeasure{i}")
        measure = "" if raw_measure is None else str(raw_measure).strip()
        out.append(MealIngredient(name=name, measure=measure))
    return out


def meal_summary_z_raw(meal: dict) -> MealSummary:
    try:
        return MealSummary.model_validate(meal)
    except ValidationError as e:
        raise MealDBParseError("Niepoprawny skrót przepisu w odpowiedzi API") from e


def meal_detail_z_raw(meal: dict) -> MealDetail:
    try:
        return MealDetail.model_validate(
            {**meal, "ingredients": _skladniki_z_raw(meal)}
        )
    except ValidationError as e:
        raise MealDBParseError("Niepoprawny przepis w odpowiedzi API") from e