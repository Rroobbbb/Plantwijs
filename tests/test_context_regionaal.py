"""Regionale zinnen in context_descriptions.yaml (dec 2026, Duiven-klacht).

De landelijke verhalen mogen geen streekclaims meer bevatten; die staan in
`regionaal`-blokken en verschijnen alleen in de eigen provincie(s).
"""

from __future__ import annotations

import os
import sys

import pytest
import yaml

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantwijs.services import context as ctx  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTEXT = os.path.join(ROOT, "content", "context_descriptions.yaml")

PROVINCIE_IDS = {"drenthe", "flevoland", "friesland", "gelderland", "groningen",
                 "limburg", "noord-brabant", "noord-holland", "overijssel",
                 "utrecht", "zeeland", "zuid-holland"}


def _b(categorie, waarde, provincie=None):
    blok = ctx.beschrijf(categorie, waarde, provincie=provincie)
    assert blok, (categorie, waarde)
    return blok["ontstaan"] + " || " + " | ".join(blok["versterken"])


def test_regionaal_blokken_geldig():
    with open(CONTEXT, encoding="utf-8") as f:
        cats = yaml.safe_load(f)["categorieen"]
    gezien = 0
    for cat, entries in cats.items():
        for e in entries or []:
            for r in e.get("regionaal") or []:
                gezien += 1
                assert set(r) <= {"provincies", "ontstaan", "versterken"}, (cat, e.get("id"))
                assert r.get("provincies"), (cat, e.get("id"))
                for p in r["provincies"]:
                    assert p in PROVINCIE_IDS, (cat, e.get("id"), p)
                assert r.get("ontstaan") or r.get("versterken"), (cat, e.get("id"))
    assert gezien >= 20, "verwacht tientallen regionaal-blokken na de regionalisering"


def test_rivierkom_zonder_provincie_landelijk():
    tekst = _b("nsn", "Rivierkom")
    for streek in ("Langbroek", "Lopikerwaard", "Betuwe", "Krimpenerwaard"):
        assert streek not in tekst, streek


def test_rivierkom_utrecht_en_gelderland():
    utrecht = _b("nsn", "Rivierkom", provincie="utrecht")
    assert "Langbroekerwetering" in utrecht
    assert "Betuwe" not in utrecht
    gelderland = _b("nsn", "Rivierkom", provincie="gelderland")
    assert "Betuwe" in gelderland
    assert "Langbroek" not in gelderland and "Lopikerwaard" not in gelderland


def test_laagveen_krimpenerwaard_alleen_zuid_holland():
    """De klacht: in Friesland werd naar de Krimpenerwaard verwezen."""
    for cat, waarde in (("fgr", "Laagveengebied"), ("nsn", "Laagveenvlakte")):
        assert "Krimpenerwaard" not in _b(cat, waarde), (cat, waarde)
        assert "Krimpenerwaard" not in _b(cat, waarde, provincie="friesland"), (cat, waarde)
        assert "Krimpenerwaard" in _b(cat, waarde, provincie="zuid-holland"), (cat, waarde)


def test_hogere_zandgronden_texel_alleen_noord_holland():
    landelijk = _b("fgr", "Hogere zandgronden")
    assert "Texel" not in landelijk
    assert "Friese Wouden" not in landelijk
    assert "Texel" in _b("fgr", "Hogere zandgronden", provincie="noord-holland")
    assert "Friese Wouden" in _b("fgr", "Hogere zandgronden", provincie="friesland")


def test_onbekende_provincie_is_landelijk():
    assert _b("nsn", "Rivierkom", provincie="poortugaal") == _b("nsn", "Rivierkom")
    assert _b("nsn", "Rivierkom", provincie=None) == _b("nsn", "Rivierkom")
