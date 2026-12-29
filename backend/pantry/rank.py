from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PrzepisSkladniki:
    recipe_id: int
    name: str
    ingredient_names: list[str]


@dataclass(frozen=True)
class WynikRankingu:
    recipe_id: int
    name: str
    coverage: float
    have_count: int
    need_count: int
    missing: list[str]


def _norm(nazwa: str) -> str:
    return nazwa.strip().lower()


def rankuj_spiżarnie(
    posiadane: list[str],
    przepisy: list[PrzepisSkladniki],
) -> list[WynikRankingu]:
    zestaw = {_norm(x) for x in posiadane if x and x.strip()}

    wyniki: list[WynikRankingu] = []
    for p in przepisy:
        pary: list[tuple[str, str]] = []
        for raw in p.ingredient_names:
            if not raw or not raw.strip():
                continue
            pary.append((raw.strip(), _norm(raw)))

        if not pary:
            continue

        brakuje: list[str] = []
        mam = 0
        for wyswietlana, klucz in pary:
            if klucz in zestaw:
                mam += 1
            else:
                brakuje.append(wyswietlana)

        brakuje.sort()
        need = len(pary)
        coverage = mam / need if need else 0.0

        wyniki.append(
            WynikRankingu(
                recipe_id=p.recipe_id,
                name=p.name,
                coverage=coverage,
                have_count=mam,
                need_count=need,
                missing=brakuje,
            )
        )

    wyniki.sort(key=lambda w: (-w.coverage, len(w.missing), w.recipe_id))
    return wyniki