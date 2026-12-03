"""Tests voor het adviesblok "Groen in stad en dorp" (U4).

PDOK- en NSN-lookups worden gemonkeypatcht (patroon uit test_advies.py).
"""

from __future__ import annotations

import json
import os
import sys

import pandas as pd
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantwijs.main import app  # noqa: E402
from plantwijs.routers import advies as advies_router  # noqa: E402
from plantwijs.services import advies as advies_service  # noqa: E402

UTRECHT = {"lat": 52.0907, "lon": 5.1214}
VELUWE = {"lat": 52.078, "lon": 5.89}


@pytest.fixture(scope="module")
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture(autouse=True)
def _verse_cache():
    advies_service.reload_stad_dorp_cache()
    yield
    advies_service.reload_stad_dorp_cache()


def _mock_bronnen(monkeypatch, *, fgr="Hogere zandgronden", nsn="Dekzandrug",
                  bodem=("zand", {}), gwt=("droog", {}, "VIo"),
                  ahn=("12.34", {}), gmm=("Dekzandrug", {})):
    def _vast(waarde):
        return lambda *_a, **_k: waarde

    monkeypatch.setattr(advies_router, "fgr_from_point", _vast(fgr))
    monkeypatch.setattr(advies_router, "nsn_from_point", _vast(nsn))
    monkeypatch.setattr(advies_router, "bodem_from_bodemkaart", _vast(bodem))
    monkeypatch.setattr(advies_router, "vocht_from_gwt", _vast(gwt))
    monkeypatch.setattr(advies_router, "ahn_from_wms", _vast(ahn))
    monkeypatch.setattr(advies_router, "gmm_from_wms", _vast(gmm))
    monkeypatch.setattr(advies_router, "provincie_blok", _vast(
        {"id": "gelderland", "naam": "Gelderland", "gemeente": "Apeldoorn",
         "organisatie": {"naam": "Stichting Landschapsbeheer Gelderland",
                         "url": "https://slgelderland.nl"}}))


def _check_gevuld(blok):
    assert blok is not None
    assert blok["intro"]
    assert len(blok["waarden"]) == 6
    assert len(blok["keuzecriteria"]) == 10
    assert len(blok["planttips"]) == 8
    assert blok["doorverwijzing"]
    sug = blok["soortsuggesties"]
    assert 3 <= len(sug) <= advies_service.MAX_SOORTSUGGESTIES
    for s in sug:
        assert s["naam"] and s["wetenschappelijke_naam"]
        assert {"naam", "wetenschappelijke_naam", "hoogte", "standplaats_licht"} <= set(s)
        h = advies_service.max_hoogte_m(s["hoogte"])
        assert h is not None and h <= 12


# ───────────────────── (a) FGR "Niet indeelbaar"
def test_niet_indeelbaar_geeft_stad_dorp(client: TestClient, monkeypatch):
    _mock_bronnen(monkeypatch, fgr="Niet indeelbaar", nsn=None,
                  bodem=(None, {}), gwt=(None, {}, None), gmm=(None, {}))
    r = client.get("/advies/geo", params=UTRECHT)
    assert r.status_code == 200
    _check_gevuld(r.json()["stad_dorp"])


# ───────────────────── (b) Veluwe
def test_veluwe_geeft_geen_stad_dorp(client: TestClient, monkeypatch):
    _mock_bronnen(monkeypatch)
    r = client.get("/advies/geo", params=VELUWE)
    assert r.status_code == 200
    d = r.json()
    assert "stad_dorp" in d
    assert d["stad_dorp"] is None


# ───────────────────── (c) NSN "Antropogeen Element" met gewone FGR
def test_antropogeen_nsn_geeft_stad_dorp(client: TestClient, monkeypatch):
    _mock_bronnen(monkeypatch, fgr="Rivierengebied", nsn="Antropogeen Element",
                  bodem=("klei", {}), gwt=("vochtig", {}, "VI"))
    r = client.get("/advies/geo", params=UTRECHT)
    assert r.status_code == 200
    _check_gevuld(r.json()["stad_dorp"])


# ───────────────────── (d) ontbrekend / kapot YAML
def test_ontbrekend_yaml_geeft_null(client: TestClient, monkeypatch, tmp_path):
    monkeypatch.setattr(advies_service, "STAD_DORP_YAML_PATH", str(tmp_path / "weg.yaml"))
    _mock_bronnen(monkeypatch, fgr="Niet indeelbaar", nsn="Antropogeen Element")
    r = client.get("/advies/geo", params=UTRECHT)
    assert r.status_code == 200
    assert r.json()["stad_dorp"] is None


@pytest.mark.parametrize("inhoud", [
    "intro: [dit is: {kapot",      # syntaxfout
    "- alleen\n- een lijst\n",     # geen mapping
    "",                            # leeg bestand
])
def test_kapot_yaml_geeft_null(client: TestClient, monkeypatch, tmp_path, inhoud):
    pad = tmp_path / "stad_dorp.yaml"
    pad.write_text(inhoud, encoding="utf-8")
    monkeypatch.setattr(advies_service, "STAD_DORP_YAML_PATH", str(pad))
    _mock_bronnen(monkeypatch, fgr="Niet indeelbaar", nsn="Antropogeen Element")
    r = client.get("/advies/geo", params=UTRECHT)
    assert r.status_code == 200
    assert r.json()["stad_dorp"] is None


def test_falende_soortselectie_slopt_niets(client: TestClient, monkeypatch):
    def _boem(*_a, **_k):
        raise RuntimeError("kapot")
    monkeypatch.setattr(advies_service, "soortsuggesties_kleine_tuin", _boem)
    _mock_bronnen(monkeypatch, fgr="Niet indeelbaar", nsn=None)
    r = client.get("/advies/geo", params=UTRECHT)
    assert r.status_code == 200
    blok = r.json()["stad_dorp"]
    assert blok is not None and blok["soortsuggesties"] == []


# ───────────────────── (e) geen subsidie-inhoud
def test_geen_subsidiebedragen_of_regelingen(client: TestClient, monkeypatch):
    _mock_bronnen(monkeypatch, fgr="Niet indeelbaar", nsn="Antropogeen Element")
    r = client.get("/advies/geo", params=UTRECHT)
    blok = r.json()["stad_dorp"]
    assert blok is not None
    tekst = json.dumps(blok, ensure_ascii=False).lower()
    assert "€" not in tekst
    assert "regeling" not in tekst
    assert "http" not in tekst  # doorverwijzing zonder links naar regelingen
    # ook in de volledige respons niet
    alles = r.text.lower()
    assert "€" not in alles and "\\u20ac" not in alles
    assert "regeling" not in alles


# ───────────────────── unit: herkenning en selectie
@pytest.mark.parametrize("fgr,nsn,verwacht", [
    ("Niet indeelbaar", None, True),
    ("niet  INDEELBAAR ", None, True),
    (None, "Antropogeen Element", True),
    ("Hogere zandgronden", "Antropogeen element", True),
    ("Hogere zandgronden", "Dekzandrug", False),
    ("Noordzee", None, False),          # open zee is geen bebouwing
    (None, None, False),
    ("", "", False),
])
def test_is_bebouwd(fgr, nsn, verwacht):
    assert advies_service.is_bebouwd(fgr=fgr, nsn=nsn) is verwacht


@pytest.mark.parametrize("ruw,verwacht", [
    ("8 - 12 m", 12.0),
    ("0,75 - 1,5 m", 1.5),
    ("10", 10.0),
    ("50 - 80 cm", 0.8),
    ("", None),
    (None, None),
    ("nan", None),
    ("onbekend", None),
])
def test_max_hoogte(ruw, verwacht):
    assert advies_service.max_hoogte_m(ruw) == verwacht


def _mini_df(met_bloeitijd: bool = False) -> pd.DataFrame:
    rijen = [
        # naam, wet, status, invasief, hoogte, typen
        ("Hazelaar", "Corylus avellana", "inheems", "", "5 - 10 m", "hoogstam bomen"),
        ("Zomereik", "Quercus robur", "inheems", "", "25 - 35 m", "hoogstam bomen"),
        ("Appel", "Malus sylvestris", "inheems", "", "3 - 10 m", "halfstam bomen"),
        ("Boswilg", "Salix caprea", "inheems", "", "5 - 8 m", "hoogstam bomen"),
        ("Katwilg", "Salix viminalis", "inheems", "", "3 - 8 m", "hoogstam bomen"),
        ("Weichselboom", "Prunus mahaleb", "ingeburgerd", "", "5 - 10 m", "meerstammige bomen"),
        ("Amerikaanse vogelkers", "Prunus serotina", "ingeburgerd", "", "5 - 15 m", "meerstammige bomen"),
        ("Gele kornoelje", "Cornus mas", "inheems", "ja", "5 - 7 m", "hoogstam bomen"),
        ("Japanse kers", "Prunus serrulata", "exoot", "", "6 - 8 m", "hoogstam bomen"),
        ("Kleine maagdenpalm", "Vinca minor", "inheems", "", "0,15 - 0,2 m", ""),
        ("Mispel", "Mespilus germanica", "inheems", "", "kapot", "hoogstam bomen"),
    ]
    df = pd.DataFrame(rijen, columns=[
        "nederlandse_naam", "wetenschappelijke_naam", "status_nl", "invasief",
        "hoogte", "beplantingstypes_boomtypen"])
    df["naam"] = df["nederlandse_naam"]
    df["standplaats_licht"] = "zon / halfschaduw"
    if met_bloeitijd:
        df["bloeitijd"] = "april - mei"
    return df


def test_soortselectie_filtert_en_sorteert():
    sug = advies_service.soortsuggesties_kleine_tuin(_mini_df())
    namen = [s["naam"] for s in sug]
    # inheems eerst op naam, één wilg (per geslacht één soort), dan ingeburgerd
    assert namen == ["Appel", "Boswilg", "Hazelaar", "Weichselboom"]
    assert all("bloeitijd" not in s for s in sug)


def test_soortselectie_neemt_bloeitijd_mee_als_kolom_bestaat():
    sug = advies_service.soortsuggesties_kleine_tuin(_mini_df(met_bloeitijd=True))
    assert sug and all(s["bloeitijd"] == "april - mei" for s in sug)


def test_soortselectie_max_acht_op_echte_dataset():
    sug = advies_service.soortsuggesties_kleine_tuin()
    assert 3 <= len(sug) <= 8
