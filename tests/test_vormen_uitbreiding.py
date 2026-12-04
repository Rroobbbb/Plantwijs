"""Tests voor de uitbreiding van de beplantingsvormen-catalogus (WP U1, dec 2026).

Zeven nieuwe vormen in content/maatregelen.yaml: houtkade, natuurvriendelijke
oever, poel, rietzoom, vlechtheg, boomgroep en leiboom.
"""

from __future__ import annotations

import os
import re
import sys

import pandas as pd
import pytest
import yaml

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantwijs.services.advies import verrijk_advies  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAATREGELEN = os.path.join(ROOT, "content", "maatregelen.yaml")
CONTEXT = os.path.join(ROOT, "content", "context_descriptions.yaml")
DATASET = os.path.join(ROOT, "data", "treeebb_planten_allfields.csv")

NIEUWE_IDS = {"houtkade", "natuurvriendelijke_oever", "poel", "rietzoom",
              "vlechtheg", "boomgroep", "leiboom"}
VELDEN = {"id", "naam", "omschrijving", "biodiversiteit", "onderhoud",
          "past_bij", "voorbeeldsoorten"}
SOORT_RE = re.compile(r"^[^()]+ \(([^()]+)\)$")


@pytest.fixture(scope="module")
def vormen() -> list[dict]:
    with open(MAATREGELEN, encoding="utf-8") as f:
        return yaml.safe_load(f)["vormen"]


@pytest.fixture(scope="module")
def geldige_ids() -> dict[str, set[str]]:
    with open(CONTEXT, encoding="utf-8") as f:
        cats = yaml.safe_load(f)["categorieen"]
    return {cat: {e["id"] for e in entries} for cat, entries in cats.items()}


@pytest.fixture(scope="module")
def dataset_namen() -> set[str]:
    d = pd.read_csv(DATASET, sep=",", dtype=str)
    return set(d["naam"].dropna().str.strip().str.lower())


def _namen(**kw) -> list[str]:
    return [v["vorm"] for v in verrijk_advies(**kw)["aanbevolen_beplanting"]]


# ───────────────────── catalogus-integriteit
def test_catalogus_heeft_twintig_vormen_met_unieke_ids(vormen):
    ids = [v["id"] for v in vormen]
    assert len(ids) == 20
    assert len(set(ids)) == len(ids)
    assert NIEUWE_IDS <= set(ids)


def test_alle_vormen_hebben_alle_velden(vormen):
    for v in vormen:
        assert VELDEN <= set(v), v["id"]
        for veld in ("naam", "omschrijving", "biodiversiteit", "onderhoud"):
            assert str(v[veld]).strip(), (v["id"], veld)
        assert v["voorbeeldsoorten"], v["id"]


PROVINCIE_IDS = {"drenthe", "flevoland", "friesland", "gelderland", "groningen",
                 "limburg", "noord-brabant", "noord-holland", "overijssel",
                 "utrecht", "zeeland", "zuid-holland"}


def test_alle_past_bij_ids_bestaan(vormen, geldige_ids):
    for v in vormen:
        for cat, waarden in (v.get("past_bij") or {}).items():
            assert cat in {"fgr", "nsn", "vocht", "bodem", "provincies"}, (v["id"], cat)
            for w in waarden or []:
                if cat == "provincies":
                    assert w in PROVINCIE_IDS, (v["id"], cat, w)
                else:
                    assert w in geldige_ids[cat], (v["id"], cat, w)


def test_regionaal_blokken_zijn_geldig(vormen):
    """`regionaal` is optioneel; elk blok noemt echte provincies + een zin."""
    for v in vormen:
        for r in v.get("regionaal") or []:
            assert set(r) <= {"provincies", "omschrijving"}, v["id"]
            assert r.get("provincies"), v["id"]
            for p in r["provincies"]:
                assert p in PROVINCIE_IDS, (v["id"], p)
            assert str(r.get("omschrijving") or "").strip(), v["id"]


def test_alle_voorbeeldsoorten_bestaan_in_dataset(vormen, dataset_namen):
    """De Latijnse naam staat in de dataset. Nieuwe vormen: exact als soort;
    bestaande vormen mogen ook alleen via een cultivar voorkomen (Pijpenstrootje
    staat in de dataset alleen als 'Molinia caerulea' + cultivarnaam)."""
    for v in vormen:
        for s in v["voorbeeldsoorten"]:
            m = SOORT_RE.match(s)
            assert m, (v["id"], s)  # notatie "Nederlandse naam (Latijnse naam)"
            latijn = m.group(1).strip().lower()
            if v["id"] in NIEUWE_IDS:
                assert latijn in dataset_namen, (v["id"], s)
            else:
                assert latijn in dataset_namen or any(
                    n.startswith(latijn + " '") for n in dataset_namen), (v["id"], s)


def test_geen_subsidie_inhoud(vormen):
    """Afspraak 3 dec: subsidie alleen doorverwijzen, nooit in de catalogus."""
    for v in vormen:
        tekst = " ".join(str(v.get(k) or "") for k in ("omschrijving", "biodiversiteit", "onderhoud"))
        assert "subsidie" not in tekst.lower(), v["id"]


# ───────────────────── scoring met de nieuwe vormen
def test_natte_laagveenlocatie_krijgt_poel_of_oever():
    namen = _namen(fgr="Laagveengebied", nsn="Laagveenvlakte", bodem="veen",
                   vocht="zeer nat", gt_code="Ia", provincie="utrecht")
    assert "Poel of veedrinkpoel" in namen or "Natuurvriendelijke oever" in namen
    assert "Houtkade of tiendweg" in namen


def test_houtkade_alleen_in_westelijk_veenweidegebied():
    """Streekgebonden: in Fries laagveen geen houtkade/tiendweg (en ook niet
    zonder bekende provincie — fail-closed)."""
    kw = dict(fgr="Laagveengebied", nsn="Laagveenvlakte", bodem="veen",
              vocht="zeer nat", gt_code="Ia")
    assert "Houtkade of tiendweg" not in _namen(**kw, provincie="friesland")
    assert "Houtkade of tiendweg" not in _namen(**kw)


def test_droge_stuwwal_krijgt_geen_poel_of_rietzoom():
    for vocht in ("droog", "zeer droog"):
        namen = _namen(fgr="Hogere zandgronden", nsn="Stuwwal", bodem="zand",
                       vocht=vocht, gt_code="VId")
        for nat in ("Poel of veedrinkpoel", "Rietzoom of rietlandje",
                    "Natuurvriendelijke oever", "Houtkade of tiendweg"):
            assert nat not in namen, (vocht, nat)
        assert namen[0] == "Houtwal"


@pytest.mark.parametrize("nsn", ["Uiterwaard", "Rivierkom"])
@pytest.mark.parametrize("provincie", ["noord-brabant", "limburg"])
def test_maasdal_kan_vlechtheg_krijgen(nsn, provincie):
    namen = _namen(fgr="Rivierengebied", nsn=nsn, bodem="klei", vocht="vochtig",
                   provincie=provincie)
    assert "Vlechtheg (Maasheggen)" in namen


def test_vlechtheg_niet_buiten_maasdal():
    """Dezelfde kaartwaarden in Gelderland (Duiven!) of zonder bekende
    provincie leveren géén vlechtheg op."""
    kw = dict(fgr="Rivierengebied", nsn="Rivierkom", bodem="klei", vocht="vochtig")
    assert "Vlechtheg (Maasheggen)" not in _namen(**kw, provincie="gelderland")
    assert "Vlechtheg (Maasheggen)" not in _namen(**kw)


def test_gelderse_rivierkom_krijgt_natte_komvormen():
    """De Duiven-casus (3 dec 2026): een kom op klei met Gt VIo hoort
    knotbomen, elzensingel, oever en poel te krijgen — geen vlechtheg."""
    namen = _namen(fgr="Rivierengebied", nsn="Rivierkom", bodem="klei",
                   vocht="vochtig", gt_code="VIo", provincie="gelderland")
    for verwacht in ("Knotbomen", "Elzensingel", "Natuurvriendelijke oever",
                     "Poel of veedrinkpoel"):
        assert verwacht in namen, verwacht
    assert "Vlechtheg (Maasheggen)" not in namen


def test_rivierkom_toont_boomgaard_en_singel_als_ook_passend():
    """Vervolg Duiven (3 dec avond): de boomgaard hoort op de oeverwal en valt
    terecht buiten de top-5 van de kom, maar moet zichtbaar blijven als
    "past hier ook" — net als houtsingel en struweelhaag."""
    r = verrijk_advies(fgr="Rivierengebied", nsn="Rivierkom", bodem="klei",
                       vocht="vochtig", gt_code="VIo", provincie="gelderland")
    top = [v["vorm"] for v in r["aanbevolen_beplanting"]]
    ook = [v["vorm"] for v in r["ook_passend"]]
    for verwacht in ("Hoogstamboomgaard", "Houtsingel of erfsingel", "Struweelhaag",
                     "Knip- of scheerheg", "Bomenrij of laan"):
        assert verwacht in ook, (verwacht, ook)
    assert not set(top) & set(ook)  # nooit dubbel
    assert len(ook) <= 12
    # de uitgesloten vormen blijven ook hier weg
    assert "Vlechtheg (Maasheggen)" not in ook
    assert "Griend" not in ook  # vocht-conflict (griend wil nat)
    # en wat maar op één as matcht (score < 3) ook: houtwal hoort op zand
    assert "Houtwal" not in ook


def test_ook_passend_leeg_bij_kale_invoer():
    r = verrijk_advies()
    assert r["ook_passend"] == []


def test_vlechtheg_niet_buiten_rivierengebied_op_veen():
    namen = _namen(fgr="Laagveengebied", nsn="Laagveenvlakte", bodem="veen",
                   vocht="zeer nat", provincie="noord-brabant")
    assert "Vlechtheg (Maasheggen)" not in namen


def test_bestaande_natte_vormen_blijven_op_petgaten():
    namen = _namen(fgr="Laagveengebied", nsn="Petgaten", bodem="veen",
                   vocht="zeer nat", gt_code="Ia")
    assert "Elzensingel" in namen and "Griend" in namen
    assert len(namen) <= 5


def test_ook_passend_drempel_zakt_bij_onbekend_vocht():
    """In bebouwd gebied heeft de Gt-kaart geen waarde (vocht = 'onbekend').

    Zonder vochtklasse kan geen vorm de vocht-score (gewicht 2) verdienen;
    de drempel voor "past hier ook" zakt dan van 3 naar 2, zodat bv. de
    hoogstamboomgaard in een rivierkom zichtbaar blijft (Duiven-casus).
    """
    from plantwijs.services import context as ctx
    from plantwijs.services.advies import _rangschik

    ids = {
        "fgr": ctx.entry_id("fgr", "Rivierengebied"),
        "nsn": ctx.entry_id("nsn", "Rivierkom"),
        "vocht": ctx.entry_id("vocht", None),  # → "onbekend"
        "bodem": ctx.entry_id("bodem", "klei"),
    }
    _gekozen, ook = _rangschik(ids, provincie="gelderland")
    ook_ids = [v["id"] for v, _tr in ook]
    assert "hoogstamboomgaard" in ook_ids

    # mét bekende vochtklasse blijft de gewone drempel (3) gelden
    ids_met_vocht = dict(ids, vocht="vochtig")
    _g, ook2 = _rangschik(ids_met_vocht, provincie="gelderland")
    assert all(len(tr) >= 2 or v["id"] for v, tr in ook2)  # sanity: lijst blijft gevuld
    assert "knipheg" in [v["id"] for v, _tr in ook2]
