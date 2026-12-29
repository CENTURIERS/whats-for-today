from __future__ import annotations

import re
from dataclasses import dataclass

_RE_SKLEJONE = re.compile(r"^(\d+(?:\.\d+)?)([a-zA-Z]+)$")
_RE_ULEPSONA = re.compile(r"^(\d+)\s+(\d+)/(\d+)\s+(.+)$")
_RE_ULAMEK = re.compile(r"^(\d+)/(\d+)\s+(.+)$")
_RE_LICZBA_RESZTA = re.compile(r"^(\d+(?:\.\d+)?)\s+(.+)$")


@dataclass(frozen=True)
class ParsedMeasure:
    raw_measure: str
    amount: float | None
    unit: str | None
    parsed: bool


def _ok(raw: str, amount: float, unit: str) -> ParsedMeasure:
    unit = unit.strip()
    if not unit:
        return ParsedMeasure(raw_measure=raw, amount=None, unit=None, parsed=False)
    return ParsedMeasure(
        raw_measure=raw, amount=amount, unit=unit, parsed=True
    )


def _fail(raw: str) -> ParsedMeasure:
    return ParsedMeasure(raw_measure=raw, amount=None, unit=None, parsed=False)


def parse_measure(text: str) -> ParsedMeasure:
    raw = (text or "").strip()
    if not raw:
        return ParsedMeasure(raw_measure="", amount=None, unit=None, parsed=False)

    m = _RE_SKLEJONE.match(raw)
    if m:
        return _ok(raw, float(m.group(1)), m.group(2))

    m = _RE_ULEPSONA.match(raw)
    if m:
        whole = int(m.group(1))
        num = int(m.group(2))
        den = int(m.group(3))
        if den == 0:
            return _fail(raw)
        amount = whole + num / den
        return _ok(raw, amount, m.group(4))

    m = _RE_ULAMEK.match(raw)
    if m:
        num = int(m.group(1))
        den = int(m.group(2))
        if den == 0:
            return _fail(raw)
        return _ok(raw, num / den, m.group(3))

    m = _RE_LICZBA_RESZTA.match(raw)
    if m:
        return _ok(raw, float(m.group(1)), m.group(2))

    return _fail(raw)