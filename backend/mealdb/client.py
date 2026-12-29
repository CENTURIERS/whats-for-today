from __future__ import annotations

import os

import httpx

from mealdb.exceptions import (
    MealDBError,
    MealDBHTTPError,
    MealDBNotFound,
    MealDBParseError,
    MealDBTimeout,
)
from mealdb.schemas import MealDetail, MealSummary, meal_detail_z_raw, meal_summary_z_raw

THEMEALDB_ROOT = "https://www.themealdb.com/api/json/v1"


class MealDBClient:
    def __init__(
        self,
        api_key: str | None = None,
        timeout: float = 10.0,
        client: httpx.AsyncClient | None = None,
    ):
        key = api_key or os.getenv("API_KEY") or "1"
        self._api_key = key
        self._timeout = timeout
        self._base = f"{THEMEALDB_ROOT}/{key}"
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(timeout=timeout)

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def __aenter__(self) -> MealDBClient:
        return self

    async def __aexit__(self, *args) -> None:
        await self.aclose()

    async def _pobierz_json(self, sciezka: str, params: dict[str, str]) -> dict:
        url = f"{self._base}/{sciezka}"
        try:
            response = await self._client.get(url, params=params, timeout=self._timeout)
        except httpx.TimeoutException as e:
            raise MealDBTimeout() from e
        except httpx.RequestError as e:
            raise MealDBError(f"Błąd połączenia z TheMealDB: {e}") from e

        if response.status_code != 200:
            raise MealDBHTTPError(response.status_code)

        try:
            data = response.json()
        except ValueError as e:
            raise MealDBParseError("Odpowiedź nie jest poprawnym JSON") from e

        if not isinstance(data, dict):
            raise MealDBParseError("Oczekiwano obiektu JSON")

        return data

    async def search_by_name(self, name: str) -> list[MealSummary]:
        data = await self._pobierz_json("search.php", {"s": name})
        meals = data.get("meals")
        if meals is None:
            return []
        if not isinstance(meals, list):
            raise MealDBParseError("Pole meals ma nieoczekiwany format")

        wyniki = []
        for item in meals:
            if isinstance(item, dict):
                wyniki.append(meal_summary_z_raw(item))
        return wyniki

    async def get_meal_by_id(self, meal_id: str) -> MealDetail:
        data = await self._pobierz_json("lookup.php", {"i": meal_id})
        meals = data.get("meals")
        if not meals:
            raise MealDBNotFound(meal_id)
        if not isinstance(meals, list) or not isinstance(meals[0], dict):
            raise MealDBParseError("Pole meals ma nieoczekiwany format")

        return meal_detail_z_raw(meals[0])