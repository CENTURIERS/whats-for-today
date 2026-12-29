import json
from pathlib import Path

import httpx
import pytest

from mealdb.client import MealDBClient
from mealdb.exceptions import MealDBHTTPError, MealDBNotFound, MealDBTimeout

FIXTURES = Path(__file__).resolve().parent.parent / "mealdb" / "fixtures"


def wczytaj_fixture(nazwa: str) -> dict:
    with (FIXTURES / nazwa).open(encoding="utf-8") as f:
        return json.load(f)


def transport_z_fixture() -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        path = str(request.url)
        if "search.php" in path:
            query = request.url.params.get("s", "")
            if query == "xyznonexistent12345":
                return httpx.Response(200, json=wczytaj_fixture("search_empty.json"))
            if query == "Arrabiata":
                return httpx.Response(200, json=wczytaj_fixture("search_hit.json"))
        if "lookup.php" in path:
            meal_id = request.url.params.get("i", "")
            if meal_id == "52771":
                return httpx.Response(200, json=wczytaj_fixture("lookup_hit.json"))
            return httpx.Response(200, json=wczytaj_fixture("lookup_empty.json"))
        return httpx.Response(404, text="not found")

    return httpx.MockTransport(handler)


@pytest.fixture
async def klient():
    transport = transport_z_fixture()
    async with httpx.AsyncClient(transport=transport) as http:
        client = MealDBClient(api_key="1", client=http)
        yield client


@pytest.mark.asyncio
async def test_search_trafienie(klient: MealDBClient):
    wyniki = await klient.search_by_name("Arrabiata")
    assert len(wyniki) == 1
    assert wyniki[0].id == "52771"
    assert "Arrabiata" in wyniki[0].name
    assert wyniki[0].category == "Vegetarian"


@pytest.mark.asyncio
async def test_search_pusto(klient: MealDBClient):
    wyniki = await klient.search_by_name("xyznonexistent12345")
    assert wyniki == []


@pytest.mark.asyncio
async def test_lookup_po_id(klient: MealDBClient):
    przepis = await klient.get_meal_by_id("52771")
    assert przepis.id == "52771"
    assert przepis.instructions
    assert len(przepis.ingredients) >= 5
    assert przepis.ingredients[0].name == "penne rigate"


@pytest.mark.asyncio
async def test_lookup_nie_znaleziono(klient: MealDBClient):
    with pytest.raises(MealDBNotFound) as err:
        await klient.get_meal_by_id("99999999")
    assert err.value.meal_id == "99999999"


@pytest.mark.asyncio
async def test_timeout():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timeout", request=request)

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(transport=transport) as http:
        klient = MealDBClient(api_key="1", client=http, timeout=1.0)
        with pytest.raises(MealDBTimeout):
            await klient.search_by_name("cokolwiek")


@pytest.mark.asyncio
async def test_blad_http():
    transport = httpx.MockTransport(
        lambda request: httpx.Response(500, text="error")
    )
    async with httpx.AsyncClient(transport=transport) as http:
        klient = MealDBClient(api_key="1", client=http)
        with pytest.raises(MealDBHTTPError) as err:
            await klient.get_meal_by_id("1")
        assert err.value.status_code == 500