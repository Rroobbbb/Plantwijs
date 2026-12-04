"""Tests voor de beplantingsplan-maker (services/plan.py + /api/plan).

De rekenregels worden per test uit een eigen fixture-YAML geladen zodat de
tests niet afhangen van de inhoud van content/plan_regels.yaml; een laatste
test controleert het echte bestand (als het er is).
"""

from __future__ import annotations

import os
import sys

import pytest
import yaml
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantwijs.main import app  # noqa: E402
from plantwijs.services import plan as plan_service  # noqa: E402

FIXTURE = {
    "meta": {"disclaimer": "Testdisclaimer."},
    "vormen": [
        {
            "id": "houtsingel", "eenheid": "m", "invoer_label": "lengte in meters",
            "standaard": 50, "min": 5, "max": 2000,
            "rijen": 3, "plantafstand_m": 1.5,
            "materiaal": "bosplantsoen 60-100 cm",
            "plantperiode": "november tot half maart",
            "aanleg": "Plant in drie rijen in driehoeksverband.",
            "bron": "Testbron singel",
        },
        {
            "id": "hoogstamboomgaard", "eenheid": "m2",
            "invoer_label": "oppervlakte in m²",
            "standaard": 400, "min": 100, "max": 20000,
            "plantafstand_m": 10,
            "materiaal": "hoogstam, maat 10-12",
            "plantperiode": "november tot maart",
            "aanleg": "Plant in een raster van tien bij tien meter.",
            "bron": "Testbron boomgaard",
        },
        {
            "id": "solitaire_boom", "eenheid": "stuks",
            "invoer_label": "aantal bomen", "standaard": 1, "min": 1, "max": 50,
            "materiaal": "hoogstam", "plantperiode": "november tot maart",
            "aanleg": "Geef de boom ruimte.", "bron": "Testbron solitair",
        },
        {
            "id": "poel", "eenheid": "m2", "invoer_label": "oppervlakte in m²",
            "standaard": 150, "min": 25, "max": 2000, "advies_only": True,
            "aanleg": "Graaf met flauwe taluds en houd de noordoever open.",
            "bron": "Testbron poel",
        },
        {
            "id": "vlechtheg", "eenheid": "m", "invoer_label": "lengte in meters",
            "standaard": 25, "min": 5, "max": 1000,
            "rijen": 1, "plantafstand_m": 0.25,
            "mix": {"Eenstijlige meidoorn (Crataegus monogyna)": 80},
            "materiaal": "bosplantsoen", "plantperiode": "winter",
            "aanleg": "Plant dicht op elkaar.", "bron": "Testbron vlechtheg",
        },
        {
            # soortkeuze "een": traditioneel één soort per rij (knotbomencasus)
            "id": "knotbomen", "eenheid": "m", "invoer_label": "lengte in meters",
            "standaard": 60, "min": 6, "max": 2000,
            "rijen": 1, "plantafstand_m": 6,
            "soortkeuze": "een",
            "soortkeuze_toelichting": "Een knotbomenrij bestaat uit één soort.",
            "aanleg_stappen": ["Zet de staken uit.", "Plant en knot op hoogte."],
            "beheer": "Knot elke drie tot zes jaar in de winter.",
            "meer_lezen": [{"titel": "Testblad knotbomen",
                            "url": "https://voorbeeld.test/knotbomen"}],
            "materiaal": "staak 250-300 cm", "plantperiode": "winter",
            "aanleg": "Plant op zes meter.", "bron": "Testbron knotbomen",
        },
    ],
}


@pytest.fixture()
def regels(tmp_path, monkeypatch):
    pad = tmp_path / "plan_regels.yaml"
    pad.write_text(yaml.safe_dump(FIXTURE, allow_unicode=True), encoding="utf-8")
    monkeypatch.setattr(plan_service, "PLAN_YAML_PATH", str(pad))
    plan_service.reload_cache()
    yield
    plan_service.reload_cache()


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)


# ───────────────────── berekening
def test_lijnvorm_rekent_rijen_maal_afstand(regels):
    p = plan_service.bereken([("houtsingel", 100)])
    v = p["vormen"][0]
    # ceil(100 / 1.5) = 67 planten per rij × 3 rijen
    assert v["aantal_planten"] == 201
    assert sum(s["aantal"] for s in v["soorten"]) == 201
    assert v["beheer"]  # onderhoud uit maatregelen.yaml
    assert p["totaal_planten"] == 201


def test_vlak_rekent_rasterafstand(regels):
    p = plan_service.bereken([("hoogstamboomgaard", 1000)])
    assert p["vormen"][0]["aantal_planten"] == 10  # 1000 / (10 m)²


def test_stuks_is_het_aantal_zelf(regels):
    p = plan_service.bereken([("solitaire_boom", 3)])
    assert p["vormen"][0]["aantal_planten"] == 3


def test_advies_only_geeft_geen_aantallen_wel_aanleg(regels):
    p = plan_service.bereken([("poel", 150)])
    v = p["vormen"][0]
    assert v["advies_only"] is True
    assert v["aantal_planten"] is None
    assert v["soorten"] == []
    assert "noordoever" in v["aanleg"]
    assert p["totaal_planten"] == 0


def test_mix_percentages_sturen_de_verdeling(regels):
    p = plan_service.bereken([("vlechtheg", 25)])
    v = p["vormen"][0]
    assert v["aantal_planten"] == 100  # 25 m / 0.25 m
    per_soort = {s["soort"]: s["aantal"] for s in v["soorten"]}
    assert per_soort["Eenstijlige meidoorn (Crataegus monogyna)"] == 80
    assert sum(per_soort.values()) == 100


def test_soortkeuze_een_rekent_met_een_soort(regels):
    """Knotbomencasus: traditioneel één soort per rij, standaard de eerste."""
    p = plan_service.bereken([("knotbomen", 300)])
    v = p["vormen"][0]
    assert v["soortkeuze"] == "een"
    assert v["aantal_planten"] == 50
    assert len(v["soorten"]) == 1, "zonder keuze rekent een een-vorm met één soort"
    assert v["soorten"][0]["soort"].startswith("Schietwilg"), "eerste voorbeeldsoort is de standaard"
    assert v["soorten"][0]["aantal"] == 50
    assert len(v["alle_soorten"]) > 1, "de volledige lijst blijft beschikbaar om te wisselen"
    assert v["soortkeuze_toelichting"]
    assert v["aanleg_stappen"] == ["Zet de staken uit.", "Plant en knot op hoogte."]
    assert v["beheer"].startswith("Knot elke")  # rekenregel wint van maatregelen-onderhoud
    assert v["meer_lezen"][0]["url"].startswith("https://")


def test_kies_parameter_stuurt_de_soorten(regels):
    # een-vorm: wissel naar zwarte els
    keuzes = plan_service.parse_keuzes(["knotbomen:alnus-glutinosa"])
    p = plan_service.bereken([("knotbomen", 300)], keuzes=keuzes)
    v = p["vormen"][0]
    assert [s["soort"] for s in v["soorten"]] == ["Zwarte els (Alnus glutinosa)"]
    assert v["soorten"][0]["aantal"] == 50

    # mix-vorm: beperk tot twee soorten → gelijke verdeling, mix-percentages vervallen
    keuzes2 = plan_service.parse_keuzes(["vlechtheg:crataegus-monogyna,prunus-spinosa"])
    p2 = plan_service.bereken([("vlechtheg", 25)], keuzes=keuzes2)
    per_soort = {s["soort"]: s["aantal"] for s in p2["vormen"][0]["soorten"]}
    assert len(per_soort) == 2
    assert sum(per_soort.values()) == 100
    assert max(per_soort.values()) - min(per_soort.values()) <= 1  # gelijk verdeeld

    # onbekende slugs vallen stil terug op de standaard
    p3 = plan_service.bereken([("knotbomen", 300)],
                              keuzes=plan_service.parse_keuzes(["knotbomen:bestaat-niet"]))
    assert p3["vormen"][0]["soorten"][0]["soort"].startswith("Schietwilg")


def test_bestellijst_telt_alles_op(regels):
    p = plan_service.bereken([("houtsingel", 100), ("knotbomen", 300)])
    assert p["totaal_planten"] == 251
    lijst = {b["soort"]: b["aantal"] for b in p["bestellijst"]}
    assert sum(lijst.values()) == 251
    # de knotbomen-soort (schietwilg) telt mee in het totaaloverzicht
    assert any(s.startswith("Schietwilg") for s in lijst)
    # aflopend gesorteerd
    aantallen = [b["aantal"] for b in p["bestellijst"]]
    assert aantallen == sorted(aantallen, reverse=True)


def test_hoeveelheid_wordt_geklemd_en_onbekende_vorm_overgeslagen(regels):
    p = plan_service.bereken([("houtsingel", 999999), ("tuinkabouter", 3)])
    assert p["vormen"][0]["hoeveelheid"] == 2000  # max uit de regel
    assert p["overgeslagen"] == ["tuinkabouter"]


def test_markdown_bevat_aantallen_en_disclaimer(regels):
    md = plan_service.plan_markdown(plan_service.bereken(
        [("houtsingel", 100), ("poel", 150)]))
    assert "# Jouw beplantingsplan" in md
    assert "Benodigde planten:** 201" in md
    assert "## Bestellijst (alles samen)" in md
    assert "Testdisclaimer." in md


# ───────────────────── routes
def test_api_plan_vormen(regels, client):
    d = client.get("/api/plan/vormen").json()
    assert d["beschikbaar"] is True
    ids = [v["id"] for v in d["vormen"]]
    assert "houtsingel" in ids and "poel" in ids
    singel = next(v for v in d["vormen"] if v["id"] == "houtsingel")
    assert singel["eenheid_label"] == "meter"
    assert singel["naam"] == "Houtsingel of erfsingel"
    # één herkenbare zin uit maatregelen.yaml voor bij het plaatje
    assert singel["kort"].startswith("Een houtsingel is")
    assert singel["kort"].endswith(".")


def test_api_plan_json_en_md(regels, client):
    r = client.get("/api/plan", params=[("vorm", "houtsingel:100"), ("vorm", "poel:150")])
    assert r.status_code == 200
    d = r.json()
    assert [v["id"] for v in d["vormen"]] == ["houtsingel", "poel"]
    assert "bestellijst" in d

    # kies-parameter werkt over de route
    r2 = client.get("/api/plan", params=[("vorm", "knotbomen:300"),
                                         ("kies", "knotbomen:alnus-glutinosa")])
    soorten = r2.json()["vormen"][0]["soorten"]
    assert [s["soort"] for s in soorten] == ["Zwarte els (Alnus glutinosa)"]

    md = client.get("/api/plan", params=[("vorm", "houtsingel:100"), ("format", "md")])
    assert md.status_code == 200
    assert md.headers["content-type"].startswith("text/markdown")
    assert "Benodigde planten" in md.text


def test_api_plan_zonder_vormen_geeft_422(regels, client):
    r = client.get("/api/plan")
    assert r.status_code == 422
    assert r.json()["error"] == "vormen_ontbreken"


def test_ontbrekend_regelbestand_is_stil(tmp_path, monkeypatch, client):
    monkeypatch.setattr(plan_service, "PLAN_YAML_PATH",
                        str(tmp_path / "bestaat_niet.yaml"))
    plan_service.reload_cache()
    try:
        assert plan_service.beschikbaar() is False
        d = client.get("/api/plan", params=[("vorm", "houtsingel:100")]).json()
        assert d["vormen"] == [] and d["overgeslagen"] == ["houtsingel"]
    finally:
        plan_service.reload_cache()


# ───────────────────── het echte bestand (zodra aanwezig)
def test_echte_plan_regels_geldig():
    pad = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "content", "plan_regels.yaml")
    if not os.path.exists(pad):
        pytest.skip("content/plan_regels.yaml is er nog niet")
    plan_service.reload_cache()
    try:
        opties = plan_service.invoer_opties()
        assert len(opties) >= 10, "verwacht rekenregels voor de meeste vormen"
        with open(pad, encoding="utf-8") as f:
            inhoud = f.read().lower()
        assert "subsidie" not in inhoud
        raw = yaml.safe_load(open(pad, encoding="utf-8"))
        for r in raw["vormen"]:
            assert str(r.get("bron") or "").strip(), (r.get("id"), "bron ontbreekt")
            # sinds dec 2026: per vorm is vastgelegd of je één soort kiest
            # (knotbomen, laan …) of juist mengt — inhoudelijk bepaald, met bron
            assert r.get("soortkeuze") in ("een", "mix"), (
                r.get("id"), "soortkeuze ontbreekt of ongeldig")
            if r.get("soortkeuze") == "een":
                assert str(r.get("soortkeuze_toelichting") or "").strip(), (
                    r.get("id"), "een-vorm zonder toelichting")
            for link in (r.get("meer_lezen") or []):
                assert str(link.get("url") or "").startswith("https://"), (
                    r.get("id"), "meer_lezen zonder https-url")
        # elke berekenbare vorm levert ook echt een aantal op
        for o in opties:
            if o["advies_only"]:
                continue
            p = plan_service.bereken([(o["id"], o["standaard"] or o["min"])])
            assert p["vormen"] and p["vormen"][0]["aantal_planten"], o["id"]
    finally:
        plan_service.reload_cache()


def test_elzensingel_bijmenging_vervangt_de_els_niet():
    """Aanvullende menging (echte YAML): de els blijft de rij zelf.

    Bijsoorten komen er bóven op (ondergroei/bijmenging) en delen niet de
    plantplekken van de hoofdsoort — anders dan bij een knotbomenrij, waar
    soorten elkaar afwisselen op dezelfde plekken.
    """
    plan_service.reload_cache()
    try:
        # standaard: alleen de els, één per meter
        p = plan_service.bereken([("elzensingel", 100)])
        v = p["vormen"][0]
        assert v["menging"] == "aanvullend"
        assert [s["soort"] for s in v["soorten"]] == ["Zwarte els (Alnus glutinosa)"]
        assert v["soorten"][0]["aantal"] == 100

        # bijmenging gekozen: els houdt 100, de bijsoort komt erbij
        keuzes = plan_service.parse_keuzes(["elzensingel:prunus-padus"])
        p2 = plan_service.bereken([("elzensingel", 100)], keuzes=keuzes)
        per = {s["soort"]: s["aantal"] for s in p2["vormen"][0]["soorten"]}
        assert per["Zwarte els (Alnus glutinosa)"] == 100
        assert per["Vogelkers (Prunus padus)"] >= 1
        assert p2["totaal_planten"] > 100

        # eigen aantallen winnen; de hoofdsoort doet altijd mee
        keuzes3 = plan_service.parse_keuzes(
            ["elzensingel:alnus-glutinosa=100,prunus-padus=8"])
        p3 = plan_service.bereken([("elzensingel", 100)], keuzes=keuzes3)
        per3 = {s["soort"]: s["aantal"] for s in p3["vormen"][0]["soorten"]}
        assert per3 == {"Zwarte els (Alnus glutinosa)": 100,
                        "Vogelkers (Prunus padus)": 8}
        assert p3["totaal_planten"] == 108

        # knotbomen blijft vervangend: soorten delen de plekken
        p4 = plan_service.bereken(
            [("knotbomen", 300)],
            keuzes=plan_service.parse_keuzes(["knotbomen:salix-alba,alnus-glutinosa"]))
        assert sum(s["aantal"] for s in p4["vormen"][0]["soorten"]) == 50
    finally:
        plan_service.reload_cache()
