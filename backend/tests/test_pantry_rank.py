import pytest

from pantry.rank import PrzepisSkladniki, rankuj_spiżarnie


def test_kolejnosc_po_coverage_potem_braki():
    przepisy = [
        PrzepisSkladniki(1, "A", ["a", "b", "c", "d"]),
        PrzepisSkladniki(2, "B", ["a", "b"]),
        PrzepisSkladniki(3, "C", ["a", "b", "c"]),
    ]
    wynik = rankuj_spiżarnie(["a", "b"], przepisy)

    assert [w.recipe_id for w in wynik] == [2, 3, 1]
    assert wynik[0].coverage == 1.0 and wynik[0].missing == []
    assert wynik[1].coverage == pytest.approx(2 / 3)
    assert wynik[1].missing == ["c"]
    assert wynik[2].coverage == 0.5
    assert wynik[2].missing == ["c", "d"]


def test_remis_coverage_sort_po_liczbie_brakow():
    przepisy = [
        PrzepisSkladniki(1, "A", ["a", "b", "c", "d"]),
        PrzepisSkladniki(2, "B", ["a", "b", "c", "e"]),
    ]
    wynik = rankuj_spiżarnie(["a", "b", "c"], przepisy)

    assert wynik[0].coverage == wynik[1].coverage == 0.75
    assert len(wynik[0].missing) == len(wynik[1].missing) == 1
    assert wynik[0].recipe_id == 1
    assert wynik[1].recipe_id == 2


def test_lista_brakow_i_case_insensitive():
    przepisy = [
        PrzepisSkladniki(10, "Test", ["Cebula", "Czosnek", "Sól"]),
    ]
    wynik = rankuj_spiżarnie(["cebula"], przepisy)

    assert wynik[0].have_count == 1
    assert wynik[0].need_count == 3
    assert wynik[0].missing == ["Czosnek", "Sól"]


def test_pomija_przepis_bez_skladnikow():
    przepisy = [
        PrzepisSkladniki(1, "Pusty", []),
        PrzepisSkladniki(2, "Jeden", ["mąka"]),
    ]
    wynik = rankuj_spiżarnie(["mąka"], przepisy)
    assert len(wynik) == 1
    assert wynik[0].recipe_id == 2


@pytest.mark.parametrize(
    "spiżarnia, oczekiwane_braki",
    [
        ([], ["x", "y"]),
        (["x"], ["y"]),
        (["x", "y"], []),
    ],
)
def test_braki_przy_roznej_spizarni(spiżarnia, oczekiwane_braki):
    przepisy = [PrzepisSkladniki(5, "Para", ["x", "y"])]
    w = rankuj_spiżarnie(spiżarnia, przepisy)[0]
    assert w.missing == oczekiwane_braki
    assert w.coverage == pytest.approx((2 - len(oczekiwane_braki)) / 2)