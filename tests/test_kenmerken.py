"""Tests voor de soortkenmerken-verrijking (content/soortkenmerken.yaml +
scripts/verrijk_kenmerken.py).

Het kennisbestand is gecureerd uit De Landschapswijzer (Landschap Erfgoed
Utrecht, 2021). Het script zet de kenmerken als kolommen elementen / bloeitijd /
verdraagt / eetbaar / eetbaar_toelichting in data/treeebb_planten_allfields.csv.
"""

from __future__ import annotations

import hashlib
import importlib.util
import os
import shutil
import sys

import pytest
import yaml
from fastapi.testclient import TestClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from plantwijs.main import app  # noqa: E402
from plantwijs.services import dataset  # noqa: E402

KENMERKEN_YAML = os.path.join(ROOT, "content", "soortkenmerken.yaml")
MAATREGELEN_YAML = os.path.join(ROOT, "content", "maatregelen.yaml")
CSV_PAD = os.path.join(ROOT, "data", "treeebb_planten_allfields.csv")

KOLOMMEN = ("elementen", "bloeitijd", "verdraagt", "eetbaar", "eetbaar_toelichting")

# Termen uit de bron die (bewust) niet op een vorm-id mappen.
VRIJE_TERMEN = {
    "haag", "bosje", "bosrand", "randstruweel", "bos", "hakhout",
    "opgaande boom", "laagblijvende beplanting", "langs dijken en wegen",
}
# Vorm-id's die een parallel werkpakket aan maatregelen.yaml toevoegt.
AANSTAANDE_VORMEN = {"houtkade", "leiboom", "boomgroep", "vlechtheg"}
BEHEERVORMEN = {"afzetten", "knotten", "snoeien", "scheren", "leivorm"}


def _laad_yaml(pad: str) -> dict:
    with open(pad, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


@pytest.fixture(scope="module")
def kenmerken() -> dict:
    return _laad_yaml(KENMERKEN_YAML)


@pytest.fixture(scope="module")
def vorm_ids() -> set:
    return {v["id"] for v in _laad_yaml(MAATREGELEN_YAML)["vormen"]}


@pytest.fixture(scope="module")
def df():
    return dataset.get_df()


@pytest.fixture(scope="module")
def script():
    pad = os.path.join(ROOT, "scripts", "verrijk_kenmerken.py")
    spec = importlib.util.spec_from_file_location("verrijk_kenmerken", pad)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _rij(df, naam: str):
    rij = df[df["wetenschappelijke_naam"] == naam]
    assert len(rij) == 1, naam
    return rij.iloc[0]


# ───────────────────── kennisbestand
def test_yaml_parseert_en_heeft_bron(kenmerken):
    assert "Landschapswijzer" in kenmerken["meta"]["bron"]
    assert len(kenmerken["soorten"]) >= 40


def test_elementen_verwijzen_naar_bestaande_vormen(kenmerken, vorm_ids):
    toegestaan = vorm_ids | AANSTAANDE_VORMEN | VRIJE_TERMEN
    for soort, entry in kenmerken["soorten"].items():
        assert entry.get("elementen"), soort
        for el in entry["elementen"]:
            assert el in toegestaan, f"{soort}: onbekend element '{el}'"


def test_aanstaande_vormen_bestaan_zodra_toegevoegd(vorm_ids):
    ontbreekt = AANSTAANDE_VORMEN - vorm_ids
    if ontbreekt:
        pytest.skip(f"nog niet in maatregelen.yaml: {sorted(ontbreekt)}")


def test_velden_hebben_geldige_waarden(kenmerken):
    for soort, entry in kenmerken["soorten"].items():
        assert str(entry.get("bloeitijd") or "").strip(), soort
        assert set(entry.get("verdraagt") or []) <= BEHEERVORMEN, soort
        eetbaar = entry.get("eetbaar")
        assert eetbaar in (None, "ja", "nee"), soort
        if eetbaar:
            assert str(entry.get("eetbaar_toelichting") or "").strip(), soort


def test_giftige_soorten_zijn_gemarkeerd(kenmerken):
    soorten = kenmerken["soorten"]
    for naam in ("Ligustrum vulgare", "Rhamnus catharticus", "Frangula alnus",
                 "Euonymus europaeus", "Viburnum opulus"):
        assert soorten[naam]["eetbaar"] == "nee", naam
        assert "giftig" in soorten[naam]["eetbaar_toelichting"].lower(), naam


# ───────────────────── na verrijking
def test_kolommen_bestaan(df):
    for kolom in KOLOMMEN:
        assert kolom in df.columns, kolom


def test_schietwilg_verdraagt_knotten(df):
    assert "knotten" in _rij(df, "Salix alba")["verdraagt"].split(" / ")


def test_zwarte_els_bloeit_in_februari(df):
    rij = _rij(df, "Alnus glutinosa")
    assert "februari" in rij["bloeitijd"]
    assert "houtkade" in rij["elementen"].split(" / ")


def test_cultivar_erft_kenmerken_van_zomereik(df):
    soort = _rij(df, "Quercus robur")
    cultivar = _rij(df, "Quercus robur 'Fastigiata'")
    assert soort["elementen"]
    for kolom in KOLOMMEN:
        # lege cellen komen als NaN uit de dataset-service; NaN != NaN
        assert str(cultivar[kolom]) == str(soort[kolom]), kolom


def test_vlier_eetbaar_met_waarschuwing(df):
    rij = _rij(df, "Sambucus nigra")
    assert rij["eetbaar"] == "ja"
    assert "onrijpe" in rij["eetbaar_toelichting"].lower()


def test_synoniem_hollandse_linde(df):
    assert "leiboom" in _rij(df, "Tilia x europaea")["elementen"].split(" / ")


def test_exoot_blijft_leeg(df):
    rij = df[df["wetenschappelijke_naam"] == "Abies koreana"].iloc[0]
    for kolom in KOLOMMEN:
        assert str(rij[kolom]).strip() in ("", "nan"), kolom


# ───────────────────── script
def test_basis_kandidaten(script):
    assert script.basis_kandidaten("salix alba 'chermesina'") == ["salix alba", "salix x alba"]
    assert script.basis_kandidaten("tilia x europaea 'pallida'") == ["tilia x europaea", "tilia europaea"]


def test_idempotent(script, tmp_path, monkeypatch):
    """Twee runs op een kopie van de CSV geven een byte-identiek bestand."""
    kopie = tmp_path / "treeebb_planten_allfields.csv"
    shutil.copyfile(CSV_PAD, kopie)
    monkeypatch.setattr(script, "TREEEBB_PATH", kopie)

    def digest() -> str:
        return hashlib.sha256(kopie.read_bytes()).hexdigest()

    script.main()
    eerste = digest()
    script.main()
    assert digest() == eerste
    # De CSV in data/ is al verrijkt, dus ook die verandert niet.
    with open(CSV_PAD, "rb") as fh:
        assert hashlib.sha256(fh.read()).hexdigest() == eerste


# ───────────────────── API
def test_api_plants_geeft_kenmerken_terug():
    r = TestClient(app).get("/api/plants", params={"q": "sambucus nigra"})
    assert r.status_code == 200
    items = r.json()["items"]
    assert items
    for kolom in KOLOMMEN:
        assert kolom in items[0], kolom
    assert any(it.get("eetbaar") == "ja" for it in items)
