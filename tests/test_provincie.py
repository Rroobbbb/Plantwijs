"""Tests voor de provincie-localisatie (dec 2026).

- services/provincie.py: normalisatie, reverse-lookup (gemockt), provincies.yaml;
- pdok._vochtklasse_from_gt_code: o/d-onderscheid binnen Gt VI en VII;
- regionale omschrijvingen in maatregelen.yaml via de provincie-parameter.
"""

from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantwijs.services import provincie as prov  # noqa: E402
from plantwijs.services.advies import aanbevolen_beplanting_voor_ids  # noqa: E402
from plantwijs.services.pdok import _vochtklasse_from_gt_code  # noqa: E402


# ───────────────────── normalisatie
@pytest.mark.parametrize("naam,verwacht", [
    ("Gelderland", "gelderland"),
    ("Fryslân", "friesland"),
    ("fryslan", "friesland"),
    ("Noord-Brabant", "noord-brabant"),
    ("noord brabant", "noord-brabant"),
    ("ZUID-HOLLAND", "zuid-holland"),
    ("Nordrhein-Westfalen", None),
    ("", None),
    (None, None),
])
def test_provincie_id_normalisatie(naam, verwacht):
    assert prov.provincie_id(naam) == verwacht


# ───────────────────── provincies.yaml
def test_provincies_yaml_compleet():
    """Alle 12 provincies met een organisatie (naam + https-URL)."""
    for pid in prov.PROVINCIE_IDS:
        info = prov.provincie_info(pid)
        assert info, pid
        assert info["naam"], pid
        org = info.get("organisatie")
        assert org and org["naam"], pid
        assert str(org["url"]).startswith("https://"), (pid, org)


def test_provincies_yaml_geen_subsidie():
    """Afspraak 3 dec: alleen neutraal doorverwijzen, nooit subsidie-inhoud.

    We controleren de getoonde waarden (naam, organisatie, URL); het
    YAML-commentaar mag de afspraak zelf wél benoemen.
    """
    for pid in prov.PROVINCIE_IDS:
        info = prov.provincie_info(pid) or {}
        org = info.get("organisatie") or {}
        tekst = " ".join([str(info.get("naam") or ""),
                          str(org.get("naam") or ""), str(org.get("url") or "")])
        assert "subsidie" not in tekst.lower(), pid


# ───────────────────── reverse-lookup (gemockt; geen netwerk in tests)
class _Resp:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


def _mock_reverse(monkeypatch, docs):
    prov._reverse_cached.cache_clear()
    monkeypatch.setattr(
        prov.requests, "get",
        lambda *a, **k: _Resp({"response": {"docs": docs}}))


def test_provincie_blok_gelderland(monkeypatch):
    _mock_reverse(monkeypatch, [
        {"gemeentenaam": "Duiven", "provincienaam": "Gelderland"}])
    blok = prov.provincie_blok(51.955, 6.03)
    assert blok["id"] == "gelderland"
    assert blok["naam"] == "Gelderland"
    assert blok["gemeente"] == "Duiven"
    assert blok["organisatie"]["naam"].startswith("Stichting Landschapsbeheer")
    prov._reverse_cached.cache_clear()


def test_provincie_blok_fryslan_wordt_friesland(monkeypatch):
    _mock_reverse(monkeypatch, [
        {"gemeentenaam": "Smallingerland", "provincienaam": "Fryslân"}])
    blok = prov.provincie_blok(53.1, 5.9)
    assert blok["id"] == "friesland"
    assert blok["naam"] == "Friesland"  # ABN-naam uit provincies.yaml
    prov._reverse_cached.cache_clear()


def test_provincie_blok_stil_bij_fout(monkeypatch):
    prov._reverse_cached.cache_clear()

    def _boem(*a, **k):
        raise RuntimeError("netwerk kapot")

    monkeypatch.setattr(prov.requests, "get", _boem)
    assert prov.provincie_blok(52.0, 5.0) is None
    prov._reverse_cached.cache_clear()


# ───────────────────── Gt → vochtklasse (o/d-onderscheid)
@pytest.mark.parametrize("gt,verwacht", [
    ("Ia", "zeer nat"), ("IIb", "zeer nat"), ("IIIa", "nat"),
    ("IVu", "vochtig"), ("Vbo", "vochtig"),
    ("VIo", "vochtig"),   # GHG 40-80: drooggelegde kom is vochtig, niet droog
    ("VId", "droog"),
    ("VIIo", "droog"),
    ("VIId", "zeer droog"), ("VIIId", "zeer droog"),
    # numerieke WMS-codes (productiepad)
    ("14", "vochtig"), ("15", "droog"), ("16", "droog"), ("17", "zeer droog"),
])
def test_vochtklasse_uit_gt(gt, verwacht):
    assert _vochtklasse_from_gt_code(gt) == verwacht


# ───────────────────── regionale omschrijvingen (maatregelen.yaml)
def _omschrijving(vorm_naam: str, provincie=None) -> str:
    ids = {"fgr": "rivierengebied", "nsn": "rivierkom",
           "vocht": "vochtig", "bodem": "klei"}
    for v in aanbevolen_beplanting_voor_ids(ids, provincie=provincie):
        if v["vorm"] == vorm_naam:
            return v["omschrijving"]
    return ""


def test_regionale_omschrijving_alleen_in_eigen_provincie():
    """De elzensingel krijgt per provincie zijn eigen streekzin — en landelijk
    geen enkele."""
    gelderland = _omschrijving("Elzensingel", provincie="gelderland")
    friesland = _omschrijving("Elzensingel", provincie="friesland")
    landelijk = _omschrijving("Elzensingel")
    assert gelderland and friesland and landelijk
    assert "Gelderse Vallei" in gelderland
    assert "Friese Wouden" not in gelderland
    assert "Friese Wouden" in friesland
    assert "Gelderse Vallei" not in friesland
    assert "Friese Wouden" not in landelijk and "Gelderse Vallei" not in landelijk


def test_geriefbosje_zonder_utrechtzin_buiten_utrecht():
    """De Duiven-klacht (3 dec): geen Langbroekerwetering-zin in Gelderland."""
    gelderland = _omschrijving("Klein bosje of geriefbosje", provincie="gelderland")
    assert gelderland, "geriefbosje hoort in een Gelderse kom bij het advies"
    assert "Langbroekerwetering" not in gelderland
    assert "provincie Utrecht" not in gelderland
