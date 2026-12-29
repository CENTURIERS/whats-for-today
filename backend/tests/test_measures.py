import pytest

from mealdb.measures import parse_measure


@pytest.mark.parametrize(
    "wejscie, amount, unit, parsed",
    [
        ("1/2 cup", 0.5, "cup", True),
        ("1/4 cup", 0.25, "cup", True),
        ("1 1/2 teaspoons", 1.5, "teaspoons", True),
        ("200g", 200.0, "g", True),
        ("250ml", 250.0, "ml", True),
        ("200 g", 200.0, "g", True),
        ("1 pound", 1.0, "pound", True),
        ("3 cloves", 3.0, "cloves", True),
        ("1 tin", 1.0, "tin", True),
        ("6 leaves", 6.0, "leaves", True),
        ("1/2 teaspoon", 0.5, "teaspoon", True),
    ],
)
def test_parse_sukces(wejscie, amount, unit, parsed):
    wynik = parse_measure(wejscie)
    assert wynik.raw_measure == wejscie
    assert wynik.parsed is parsed
    assert wynik.amount == amount
    assert wynik.unit == unit


@pytest.mark.parametrize(
    "wejscie",
    [
        "to taste",
        "sprinkling",
        "pinch",
        "",
        "   ",
        "bez liczby",
        "1/2",
        "1/2cup",
    ],
)
def test_parse_bez_zgadywania(wejscie):
    oczekiwany_raw = wejscie.strip()
    wynik = parse_measure(wejscie)
    assert wynik.raw_measure == oczekiwany_raw
    assert wynik.parsed is False
    assert wynik.amount is None
    assert wynik.unit is None


def test_fixture_arrabiata_miary():
    """Przykłady ze zapisanego lookup_hit.json (bez zmiany fixture)."""
    assert parse_measure("1 pound").parsed is True
    assert parse_measure("sprinkling").parsed is False
    assert parse_measure("sprinkling").raw_measure == "sprinkling"