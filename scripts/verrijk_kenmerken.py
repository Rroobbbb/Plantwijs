# verrijk_kenmerken.py
# Doel: de gescrapete TreeEbb-CSV verrijken met soortkenmerken uit het gecureerde
# kennisbestand content/soortkenmerken.yaml (bron: De Landschapswijzer, Landschap
# Erfgoed Utrecht, maart 2021). Kolommen:
#   elementen            in welke landschapselementen de soort past (" / "-gescheiden;
#                        vorm-id's uit content/maatregelen.yaml of vrije termen)
#   bloeitijd            bijv. "februari - april"
#   verdraagt            beheervormen: afzetten / knotten / snoeien / scheren / leivorm
#   eetbaar              ja / nee / leeg (bron zegt er niets over)
#   eetbaar_toelichting  korte toelichting, inclusief giftig-waarschuwingen
#
# Draaivolgorde (na elke nieuwe scrape, vanuit de projectroot):
#   1) .venv\Scripts\python.exe scripts\scraper\treeebb_scraper_allfields.py
#   2) .venv\Scripts\python.exe scripts\scraper\verrijk_treeebb_met_sl2020.py
#   3) .venv\Scripts\python.exe scripts\verrijk_ellenberg.py
#   4) .venv\Scripts\python.exe scripts\verrijk_kenmerken.py
# Stap 4 is idempotent: bestaande kenmerk-kolommen worden overschreven.
#
# Matching: op wetenschappelijke naam (kolom 'naam'), genormaliseerd. Eerst exact
# (soortnaam of synoniem uit de YAML), daarna op geslacht+soort, zodat cultivars en
# selecties de kenmerken van de basissoort erven ("Salix alba 'Chermesina'" krijgt
# die van Salix alba).

import os
import sys
import tempfile
from pathlib import Path

import pandas as pd
import yaml

# --- PADEN ---
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
TREEEBB_PATH = DATA_DIR / "treeebb_planten_allfields.csv"
KENMERKEN_PATH = PROJECT_ROOT / "content" / "soortkenmerken.yaml"

KOLOMMEN = ["elementen", "bloeitijd", "verdraagt", "eetbaar", "eetbaar_toelichting"]
LIJST_SEP = " / "

CSV_SEP = ","
CSV_ENCODING = "utf-8-sig"


# --- HULPFUNCTIES (zelfde normalisatie als verrijk_ellenberg.py) ---
def norm_naam(naam: object) -> str:
    """Lowercase, × → ' x ', nette aanhalingstekens → ', dubbele spaties weg."""
    t = str(naam or "")
    t = t.replace("×", " x ").replace("’", "'").replace("‘", "'")
    return " ".join(t.strip().lower().split())


def kern_tokens(genormaliseerd: str) -> list:
    """Tokens tot aan de cultivar: "quercus robur 'fastigiata'" → [quercus, robur]."""
    tokens = genormaliseerd.split()
    for i, t in enumerate(tokens):
        if t.startswith("'"):
            return tokens[:i]
    return tokens


def basis_kandidaten(genormaliseerd: str) -> list:
    """Geslacht + soort, hybride-notatie in beide vormen."""
    kern = kern_tokens(genormaliseerd)
    if len(kern) >= 3 and kern[1] == "x":
        return [f"{kern[0]} x {kern[2]}", f"{kern[0]} {kern[2]}"]
    if len(kern) >= 2:
        return [f"{kern[0]} {kern[1]}", f"{kern[0]} x {kern[1]}"]
    return []


def format_eetbaar(waarde: object) -> str:
    """YAML ja/nee (ook als bool ingelezen) → 'ja' / 'nee' / ''."""
    if waarde is True:
        return "ja"
    if waarde is False:
        return "nee"
    tekst = str(waarde or "").strip().lower()
    return tekst if tekst in ("ja", "nee") else ""


def kenmerk_waarden(entry: dict) -> dict:
    """Eén YAML-soort → kolomwaarden (strings)."""
    return {
        "elementen": LIJST_SEP.join(str(e).strip() for e in (entry.get("elementen") or [])),
        "bloeitijd": str(entry.get("bloeitijd") or "").strip(),
        "verdraagt": LIJST_SEP.join(str(v).strip() for v in (entry.get("verdraagt") or [])),
        "eetbaar": format_eetbaar(entry.get("eetbaar")),
        "eetbaar_toelichting": str(entry.get("eetbaar_toelichting") or "").strip(),
    }


def lees_kenmerken(path: Path) -> dict:
    """Lees soortkenmerken.yaml → {wetenschappelijke naam: entry}."""
    with open(path, encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    soorten = data.get("soorten") or {}
    if not isinstance(soorten, dict) or not soorten:
        print(f"Geen soorten gevonden in {path}")
        sys.exit(1)
    print(f"Soortkenmerken ingelezen: {len(soorten)} soorten")
    return soorten


def bouw_index(soorten: dict) -> tuple:
    """Exacte lookup (naam + synoniemen) en een geslacht+soort-lookup."""
    exact = {}
    basis = {}
    for naam, entry in soorten.items():
        entry = entry or {}
        waarden = kenmerk_waarden(entry)
        namen = [naam] + list(entry.get("synoniemen") or [])
        for n in namen:
            genorm = norm_naam(n)
            if not genorm:
                continue
            exact.setdefault(genorm, (naam, waarden))
            for kandidaat in basis_kandidaten(genorm):
                basis.setdefault(kandidaat, (naam, waarden))
    print(f"Lookup opgebouwd: {len(exact)} exacte namen, {len(basis)} basisnamen")
    return exact, basis


def verrijk(treeebb: pd.DataFrame, exact: dict, basis: dict) -> dict:
    """Vul de kenmerk-kolommen; geeft telling en gematchte bronsoorten terug."""
    kolomwaarden = {k: [] for k in KOLOMMEN}
    strategieen = []
    bronsoorten = []

    for naam in treeebb["naam"].fillna("").astype(str):
        genorm = norm_naam(naam)
        treffer = exact.get(genorm)
        strategie = "exact" if treffer else ""
        if not treffer:
            for kandidaat in basis_kandidaten(genorm):
                treffer = basis.get(kandidaat)
                if treffer:
                    strategie = "basis"
                    break
        waarden = treffer[1] if treffer else {}
        for kolom in KOLOMMEN:
            kolomwaarden[kolom].append(waarden.get(kolom, ""))
        strategieen.append(strategie)
        bronsoorten.append(treffer[0] if treffer else "")

    for kolom in KOLOMMEN:
        treeebb[kolom] = kolomwaarden[kolom]

    return {
        "exact": strategieen.count("exact"),
        "basis": strategieen.count("basis"),
        "geen": strategieen.count(""),
        "bronsoorten": bronsoorten,
    }


def rapport(treeebb: pd.DataFrame, soorten: dict, telling: dict) -> None:
    totaal = len(treeebb)
    gematcht = telling["exact"] + telling["basis"]
    geraakt = {s for s in telling["bronsoorten"] if s}
    niet_geraakt = [s for s in soorten if s not in geraakt]

    def pct(n: int, noemer: int) -> str:
        return f"{(100.0 * n / noemer):.1f}%" if noemer else "n.v.t."

    print("")
    print("--- DEKKING ---")
    print(f"Rijen in TreeEbb            : {totaal}")
    print(f"Rijen met kenmerken         : {gematcht} ({pct(gematcht, totaal)})")
    print(f"  - exacte naam/synoniem    : {telling['exact']}")
    print(f"  - via basissoort (cultivar): {telling['basis']}")
    print(f"Soorten uit YAML gebruikt   : {len(geraakt)}/{len(soorten)}")
    if niet_geraakt:
        print(f"Niet in dataset             : {', '.join(niet_geraakt)}")
    for kolom in KOLOMMEN:
        gevuld = int((treeebb[kolom].astype(str) != "").sum())
        print(f"  {kolom:<20}: {gevuld} gevuld")


def schrijf_csv(treeebb: pd.DataFrame, path: Path) -> None:
    """Schrijf de CSV atomair terug (zelfde separator en encoding)."""
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=path.name, suffix=".tmp")
    os.close(fd)
    try:
        treeebb.to_csv(tmp, index=False, sep=CSV_SEP, encoding=CSV_ENCODING)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def main() -> None:
    if not TREEEBB_PATH.exists():
        print(f"TreeEbb-CSV niet gevonden: {TREEEBB_PATH}")
        sys.exit(1)
    if not KENMERKEN_PATH.exists():
        print(f"Kennisbestand niet gevonden: {KENMERKEN_PATH}")
        sys.exit(1)

    print(f"Projectroot : {PROJECT_ROOT}")
    print(f"Kenmerken   : {KENMERKEN_PATH}")
    soorten = lees_kenmerken(KENMERKEN_PATH)
    exact, basis = bouw_index(soorten)

    for poging in range(1, 4):
        mtime_voor = TREEEBB_PATH.stat().st_mtime
        print(f"Inlezen TreeEbb... (poging {poging})")
        treeebb = pd.read_csv(
            TREEEBB_PATH, sep=CSV_SEP, dtype=str, keep_default_na=False, encoding=CSV_ENCODING
        )
        if "naam" not in treeebb.columns:
            print(f"Kolom 'naam' ontbreekt in {TREEEBB_PATH}.")
            sys.exit(1)
        print(f"TreeEbb ingelezen: {len(treeebb)} rijen, {treeebb.shape[1]} kolommen")

        telling = verrijk(treeebb, exact, basis)
        rapport(treeebb, soorten, telling)

        if TREEEBB_PATH.stat().st_mtime != mtime_voor:
            print("LET OP: de CSV is tijdens deze run gewijzigd; opnieuw proberen.")
            continue

        schrijf_csv(treeebb, TREEEBB_PATH)
        print("")
        print(f"Klaar. CSV verrijkt en opgeslagen: {TREEEBB_PATH}")
        return

    print("Gestopt: de CSV bleef tijdens elke poging veranderen.")
    sys.exit(1)


if __name__ == "__main__":
    main()
