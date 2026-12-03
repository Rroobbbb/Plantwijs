"""Tests voor het blok "Groen in stad en dorp" in de rapporten (U6).

Markdown via /advies/geo?format=md en PDF via /advies/pdf; alle bronlookups
en kaarttegels worden gemonkeypatcht (geen netwerk).
"""

from __future__ import annotations

import os
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantwijs.main import app  # noqa: E402
from plantwijs.services import advies as advies_service  # noqa: E402
from plantwijs.services import report  # noqa: E402
from plantwijs.services.rapport_md import rapport_markdown  # noqa: E402

from test_ai_toegang import _mock_bronnen as _mock_geo  # noqa: E402
from test_report import PDF_MAGIC, _is_geldige_pdf, _mock_bronnen as _mock_pdf  # noqa: E402
from test_report import _mock_tiles, _pdf_tekst  # noqa: E402

UTRECHT = {"lat": 52.0907, "lon": 5.1214}
VELUWE = {"lat": 52.078, "lon": 5.89}
KOP = "## Groen in stad en dorp"


@pytest.fixture(scope="module")
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture(autouse=True)
def _verse_cache():
    advies_service.reload_stad_dorp_cache()
    yield
    advies_service.reload_stad_dorp_cache()


# ───────────────────── markdown
def test_md_bebouwd_bevat_stad_dorp(client: TestClient, monkeypatch):
    _mock_geo(monkeypatch, fgr="Niet indeelbaar", nsn="Antropogeen Element")
    r = client.get("/advies/geo", params={**UTRECHT, "format": "md"})
    assert r.status_code == 200
    md = r.text
    assert KOP in md
    assert "### Zo kies je een boom" in md
    assert "1. " in md
    assert "### Soorten voor een kleinere tuin" in md
    assert "Bron: De Landschapswijzer" in md
    assert "None" not in md and "null" not in md
    # de sectie staat tussen de beplantingsvormen en de soortentabel
    assert md.index("## Wat kun jij doen") < md.index(KOP) < md.index("## Passende soorten")


def test_md_veluwe_zonder_stad_dorp(client: TestClient, monkeypatch):
    _mock_geo(monkeypatch)
    r = client.get("/advies/geo", params={**VELUWE, "format": "md"})
    assert r.status_code == 200
    assert "stad en dorp" not in r.text.lower()


def test_md_stad_dorp_met_lege_velden():
    tekst = rapport_markdown({"stad_dorp": {
        "titel": None, "intro": None, "waarden": [{"titel": "Verkoeling", "tekst": None}],
        "keuzecriteria": [], "planttips": None, "doorverwijzing": None, "bron": None,
        "soortsuggesties": [{"naam": "Hazelaar", "wetenschappelijke_naam": "Corylus avellana",
                             "hoogte": None, "standplaats_licht": "zon"}],
    }})
    assert KOP in tekst
    assert "Verkoeling" in tekst and "Hazelaar" in tekst
    assert "None" not in tekst


# ───────────────────── pdf
def test_pdf_bebouwd_bevat_stad_dorp(client: TestClient, monkeypatch):
    _mock_pdf(monkeypatch, fgr="Niet indeelbaar", nsn="Antropogeen Element")
    _mock_tiles(monkeypatch, gedrag="leeg")
    r = client.get("/advies/pdf", params=UTRECHT)
    assert r.status_code == 200
    assert r.content.startswith(PDF_MAGIC)
    assert _is_geldige_pdf(r.content)
    tekst = _pdf_tekst(r.content)
    assert "stad en dorp" in tekst
    assert "Zo kies je een boom" in tekst
    assert "Soorten voor een kleinere tuin" in tekst
    assert "Passende soorten" in tekst


def test_pdf_veluwe_zonder_stad_dorp(monkeypatch):
    _mock_pdf(monkeypatch)
    _mock_tiles(monkeypatch, gedrag="leeg")
    tekst = _pdf_tekst(report.maak_rapport(VELUWE["lat"], VELUWE["lon"]))
    assert "stad en dorp" not in tekst


def test_pdf_stad_dorp_fout_slopt_niets(monkeypatch):
    _mock_pdf(monkeypatch, fgr="Niet indeelbaar")
    _mock_tiles(monkeypatch, gedrag="leeg")
    monkeypatch.setattr(report, "stad_dorp",
                        lambda **_k: (_ for _ in ()).throw(RuntimeError("kapot")))
    pdf = report.maak_rapport(UTRECHT["lat"], UTRECHT["lon"])
    assert _is_geldige_pdf(pdf)
    assert "stad en dorp" not in _pdf_tekst(pdf)
