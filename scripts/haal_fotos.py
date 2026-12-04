"""Haalt rechtenvrij bruikbare foto's op voor de Beplantingswijzer.

Bron: Wikimedia Commons (via de Wikipedia-paginafoto of rechtstreeks zoeken).
Per onderwerp wordt de licentie gecontroleerd (alleen public domain, CC0,
CC BY en CC BY-SA), een thumbnail gedownload, verkleind en als JPEG opgeslagen.

Uitvoer:
  static/assets/soorten/<slug>.jpg
  static/assets/vormen/<id>.jpg
  content/fotoverantwoording.yaml
  static/beeldverantwoording.html

Gebruik:
  .venv\\Scripts\\python.exe scripts\\haal_fotos.py               # alleen ontbrekende
  .venv\\Scripts\\python.exe scripts\\haal_fotos.py --overschrijf # alles opnieuw
  .venv\\Scripts\\python.exe scripts\\haal_fotos.py --alleen-html # alleen HTML opnieuw
"""
from __future__ import annotations

import argparse
import html
import io
import re
import sys
import time
from pathlib import Path

import requests
import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "static"
ASSETS = STATIC / "assets"
YAML_PAD = ROOT / "content" / "fotoverantwoording.yaml"
HTML_PAD = STATIC / "beeldverantwoording.html"

USER_AGENT = "Beplantingswijzer/4.0 (fotoscript; beplantingswijzer.nl)"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
PAUZE = 0.3

SOORTEN = [
    "Zomereik (Quercus robur)", "Ruwe berk (Betula pendula)", "Hazelaar (Corylus avellana)",
    "Lijsterbes (Sorbus aucuparia)", "Sporkehout (Frangula alnus)", "Sleedoorn (Prunus spinosa)",
    "Zwarte els (Alnus glutinosa)", "Gelderse roos (Viburnum opulus)", "Boswilg (Salix caprea)",
    "Gewone vlier (Sambucus nigra)", "Eenstijlige meidoorn (Crataegus monogyna)",
    "Hondsroos (Rosa canina)", "Rode kornoelje (Cornus sanguinea)",
    "Kardinaalsmuts (Euonymus europaeus)", "Haagbeuk (Carpinus betulus)", "Beuk (Fagus sylvatica)",
    "Veldesdoorn (Acer campestre)", "Taxus (Taxus baccata)", "Hulst (Ilex aquifolium)",
    "Winterlinde (Tilia cordata)", "Hollandse linde (Tilia x europaea)", "Fladderiep (Ulmus laevis)",
    "Zoete kers (Prunus avium)", "Walnoot (Juglans regia)", "Tamme kastanje (Castanea sativa)",
    "Zwarte populier (Populus nigra)", "Appel (Malus domestica)", "Peer (Pyrus communis)",
    "Pruim (Prunus domestica)", "Mispel (Mespilus germanica)", "Kweepeer (Cydonia oblonga)",
    "Schietwilg (Salix alba)", "Kraakwilg (Salix fragilis)", "Gewone es (Fraxinus excelsior)",
    "Gladde iep (Ulmus minor)", "Katwilg (Salix viminalis)", "Amandelwilg (Salix triandra)",
    "Bittere wilg (Salix purpurea)", "Grauwe wilg (Salix cinerea)", "Vogelkers (Prunus padus)",
    "Egelantier (Rosa rubiginosa)", "Ruwe smele (Deschampsia cespitosa)",
    "Pijpenstrootje (Molinia caerulea)", "Gele kornoelje (Cornus mas)",
    "Wollige sneeuwbal (Viburnum lantana)", "Tweestijlige meidoorn (Crataegus laevigata)",
    "Geoorde wilg (Salix aurita)", "Zomerlinde (Tilia platyphyllos)",
]

VORMEN = {
    "houtwal": ("Houtwal", ["houtwal", "hedgebank"]),
    "houtsingel": ("Houtsingel", ["houtsingel", "hedgerow Netherlands"]),
    "struweelhaag": ("Struweelhaag", ["struweelhaag", "shrub hedgerow"]),
    "knipheg": ("Knipheg", ["meidoornhaag", "hawthorn hedge clipped"]),
    "bomenrij_laan": ("Bomenrij / laan", ["bomenlaan", "eikenlaan", "tree avenue Netherlands"]),
    "solitaire_boom": ("Solitaire boom", ["solitaire eik", "solitary oak pasture"]),
    "hoogstamboomgaard": ("Hoogstamboomgaard", ["hoogstamboomgaard", "standard orchard"]),
    "geriefbosje": ("Geriefbosje", ["geriefbosje", "geriefhoutbosje", "farm woodlot"]),
    "knotbomen": ("Knotbomen", ["knotwilgen", "pollard willows Netherlands"]),
    "griend": ("Griend", ["griend wilgen", "grienden Biesbosch", "osier bed"]),
    "elzensingel": ("Elzensingel", ["elzensingel", "alder row ditch"]),
    "bloemrijke_zoom": ("Bloemrijke zoom", ["bloemrijke akkerrand", "wildflower strip field margin"]),
    "graft": ("Graft", ["graft Zuid-Limburg", "graften heuvelland"]),
    "houtkade": ("Houtkade", ["houtkade", "tiendweg"]),
    "vlechtheg": ("Vlechtheg", ["vlechtheg", "Maasheggen", "hedgelaying"]),
    "natuurvriendelijke_oever": ("Natuurvriendelijke oever", ["natuurvriendelijke oever", "plasberm"]),
    "poel": ("Poel", ["kikkerpoel", "amfibieënpoel", "poel weiland", "farm pond"]),
    "rietzoom": ("Rietzoom", ["rietkraag", "reed fringe ditch"]),
    "boomgroep": ("Boomgroep", ["boomgroep weiland", "clump of trees pasture"]),
    "leiboom": ("Leiboom", ["leilinden", "leibomen", "pleached lime"]),
}

# Handmatig beoordeelde voorkeursbestanden (Commons-titels). Worden als eerste
# geprobeerd, maar ondergaan dezelfde licentie- en maatcontrole. Nodig waar de
# automatische eerste treffer inhoudelijk niet klopte (bijv. een straat die
# "Houtwal" heet, of een verkeerde soort als Wikipedia-paginafoto).
VOORKEUR = {
    "vormen/houtwal.jpg": ["File:Houtwal aan begin van Blokslootpolder. 17-04-2020. (actm.) 02.jpg"],
    "vormen/knipheg.jpg": ["File:Maarkedal Bossenaarstraat 10-12 geschoren haag als erfafsluiting - 192040 - onroerenderfgoed.jpg"],
    "vormen/knotbomen.jpg": ["File:Pollard willows, Arnhem, the Netherlands.jpg"],
    "vormen/elzensingel.jpg": ["File:Elzen (Alnus) langs het Prinses Margrietkanaal. 17-01-2023. (actm.) 01.jpg"],
    "vormen/bloemrijke_zoom.jpg": ["File:Blühstreifen, Ehrenbach.jpg"],
    "vormen/graft.jpg": ["File:Sint-Martens-Voeren Veld houtkanten op graften - 191711 - onroerenderfgoed.jpg",
                         "File:Ransdaal, Schaapsdries - graft.jpg"],
    "vormen/leiboom.jpg": ["File:Schalkwijk GM Provincialeweg 48-48a Leilinde en Hek.jpg"],
    "vormen/boomgroep.jpg": ["File:Grass field and clump of trees - geograph.org.uk - 6790586.jpg"],
    "vormen/houtkade.jpg": ["File:Coulisselandschap langs de Langbroekerwetering, gelegen tussen Odijk en Wijk bij Duurstede..jpg"],
    "soorten/molinia-caerulea.jpg": ["File:Molinia caerulea kz05.jpg"],
    # Wikipedia-paginafoto was een botanische plaat; liever een foto.
    "soorten/cornus-sanguinea.jpg": ["File:Cornus sanguinea in May.jpg"],
    "soorten/cydonia-oblonga.jpg": ["File:Quince Tree fruit. Cydonia oblonga Rosaceae (30291269278).jpg"],
    "soorten/ulmus-minor.jpg": ["File:Elm leaves (Ulmus minor).jpg"],
}

# Vormen waarvoor vrij zoeken alleen onbruikbare treffers geeft (straat- en
# gebouwnamen); hiervoor alleen VOORKEUR gebruiken.
NIET_VRIJ_ZOEKEN = {
    "vormen/houtkade.jpg": "zoektreffers ('houtkade', 'tiendweg') zijn straten/gebouwen, geen houtkade",
}

TOEGESTANE_MIME = {"image/jpeg", "image/png"}

sessie = requests.Session()
sessie.headers["User-Agent"] = USER_AGENT


# ---------------------------------------------------------------- hulpfuncties

def slug_van(onderwerp: str) -> str:
    m = re.search(r"\(([^)]*)\)", onderwerp)
    latijn = m.group(1) if m else onderwerp
    return re.sub(r"[^a-z0-9]+", "-", latijn.lower()).strip("-")


def latijn_van(onderwerp: str) -> str:
    m = re.search(r"\(([^)]*)\)", onderwerp)
    return m.group(1).strip() if m else onderwerp


def get(url: str, params: dict | None = None, *, binair: bool = False):
    for poging in range(5):
        time.sleep(PAUZE)
        try:
            r = sessie.get(url, params=params, timeout=60)
        except requests.RequestException as e:
            print(f"    netwerkfout ({e}); opnieuw", file=sys.stderr)
            time.sleep(2 * (poging + 1))
            continue
        if r.status_code in (429, 503):
            wacht = int(r.headers.get("Retry-After", "0") or 0) or 5 * (poging + 1)
            print(f"    HTTP {r.status_code}; wacht {wacht}s", file=sys.stderr)
            time.sleep(wacht)
            continue
        r.raise_for_status()
        return r.content if binair else r.json()
    raise RuntimeError(f"Opvragen mislukt: {url}")


def strip_html(tekst: str) -> str:
    tekst = re.sub(r"<[^>]+>", " ", tekst or "")
    tekst = html.unescape(tekst)
    return re.sub(r"\s+", " ", tekst).strip()


def licentie_ok(kort: str, meta: dict) -> bool:
    """Alleen public domain, CC0, CC BY en CC BY-SA (elke versie)."""
    if (meta.get("NonFree", {}) or {}).get("value", "").strip().lower() == "true":
        return False
    s = (kort or "").strip().lower()
    if not s:
        return False
    if re.search(r"\b(nc|nd)\b", s) or "noncommercial" in s or "noderiv" in s:
        return False
    if s.startswith(("public domain", "pd", "cc0", "cc-zero", "cc zero")):
        return True
    return bool(re.match(r"^cc[ -]by(?:[ -]sa)?(?:[ -]\d(?:\.\d)?)?(?:[ -][a-z]{2,})*$", s))


def commons_imageinfo(titels: list[str], breedte: int) -> list[dict]:
    """Imageinfo (+extmetadata) voor bestandstitels op Commons, in opgegeven volgorde."""
    if not titels:
        return []
    data = get(COMMONS_API, {
        "action": "query", "format": "json", "formatversion": "2",
        "titles": "|".join(titels), "prop": "imageinfo",
        "iiprop": "url|extmetadata|size|mime|user", "iiurlwidth": str(breedte),
    })
    paginas = {p["title"]: p for p in data.get("query", {}).get("pages", [])}
    norm = {n["from"]: n["to"] for n in data.get("query", {}).get("normalized", [])}
    uit = []
    for t in titels:
        p = paginas.get(norm.get(t, t))
        if p and not p.get("missing") and p.get("imageinfo"):
            uit.append(p)
    return uit


def commons_zoek(term: str, breedte: int, limiet: int = 30) -> list[dict]:
    data = get(COMMONS_API, {
        "action": "query", "format": "json", "formatversion": "2",
        "generator": "search", "gsrsearch": term, "gsrnamespace": "6",
        "gsrlimit": str(limiet), "prop": "imageinfo",
        "iiprop": "url|extmetadata|size|mime|user", "iiurlwidth": str(breedte),
    })
    paginas = data.get("query", {}).get("pages", [])
    paginas.sort(key=lambda p: p.get("index", 0))
    return [p for p in paginas if p.get("imageinfo")]


def wiki_paginafoto(wiki: str, titel: str) -> str | None:
    data = get(f"https://{wiki}.wikipedia.org/w/api.php", {
        "action": "query", "format": "json", "formatversion": "2",
        "titles": titel, "redirects": "1", "prop": "pageimages",
        "piprop": "name", "pilicense": "free",
    })
    for p in data.get("query", {}).get("pages", []):
        if p.get("pageimage"):
            return "File:" + p["pageimage"]
    return None


def kandidaat_info(pagina: dict) -> dict | None:
    """Zet een Commons-pagina met imageinfo om naar een bruikbare kandidaat (of None)."""
    ii = pagina["imageinfo"][0]
    if ii.get("mime") not in TOEGESTANE_MIME:
        return None
    meta = ii.get("extmetadata", {}) or {}
    kort = strip_html((meta.get("LicenseShortName") or {}).get("value", ""))
    if not licentie_ok(kort, meta):
        return None
    maker = strip_html((meta.get("Artist") or {}).get("value", "")) \
        or strip_html((meta.get("Credit") or {}).get("value", "")) \
        or (f"{ii['user']} (uploader op Wikimedia Commons)" if ii.get("user") else "") \
        or "onbekend (zie bronpagina)"
    return {
        "titel": pagina["title"],
        "bron": ii.get("descriptionurl", ""),
        "maker": maker,
        "licentie": kort,
        "licentie_url": strip_html((meta.get("LicenseUrl") or {}).get("value", "")),
        "thumb": ii.get("thumburl") or ii.get("url"),
        "breedte": ii.get("width", 0),
        "hoogte": ii.get("height", 0),
    }


def download_en_sla_op(kand: dict, doel: Path, max_langste: int | None, max_breedte: int | None) -> bool:
    try:
        ruw = get(kand["thumb"], binair=True)
        img = Image.open(io.BytesIO(ruw))
        img.load()
    except Exception as e:  # noqa: BLE001
        print(f"    downloaden/openen mislukt: {e}")
        return False
    if img.mode != "RGB":
        if img.mode in ("RGBA", "LA", "P"):
            img = img.convert("RGBA")
            achter = Image.new("RGB", img.size, (255, 255, 255))
            achter.paste(img, mask=img.split()[-1])
            img = achter
        else:
            img = img.convert("RGB")
    if max_langste:
        img.thumbnail((max_langste, max_langste), Image.LANCZOS)
    if max_breedte and img.width > max_breedte:
        img = img.resize((max_breedte, round(img.height * max_breedte / img.width)), Image.LANCZOS)
    if img.width < 300:
        print(f"    te smal na verkleinen ({img.width}px)")
        return False
    doel.parent.mkdir(parents=True, exist_ok=True)
    img.save(doel, "JPEG", quality=82, optimize=True)
    return True


def entry(bestand: str, onderwerp: str, kand: dict) -> dict:
    return {
        "bestand": bestand, "onderwerp": onderwerp, "titel": kand["titel"],
        "bron": kand["bron"], "maker": kand["maker"], "licentie": kand["licentie"],
        "licentie_url": kand["licentie_url"],
    }


# ---------------------------------------------------------------- soorten

def zoek_soort(onderwerp: str, doel: Path) -> dict | None:
    latijn = latijn_van(onderwerp)
    varianten = [latijn]
    if " x " in latijn:
        varianten.append(latijn.replace(" x ", " × "))
    geprobeerd: set[str] = set()
    # 1. Paginafoto van Wikipedia (en, dan nl)
    for wiki in ("en", "nl"):
        for titel in varianten:
            bestand = wiki_paginafoto(wiki, titel)
            if not bestand or bestand in geprobeerd:
                continue
            geprobeerd.add(bestand)
            for p in commons_imageinfo([bestand], 960):
                kand = kandidaat_info(p)
                if kand and download_en_sla_op(kand, doel, 480, None):
                    print(f"    {wiki}.wikipedia-paginafoto: {kand['titel']} [{kand['licentie']}]")
                    return kand
    # 2. Rechtstreeks zoeken op Commons
    for titel in varianten:
        for p in commons_zoek(titel, 960, 20):
            if p["title"] in geprobeerd:
                continue
            geprobeerd.add(p["title"])
            kand = kandidaat_info(p)
            if kand and download_en_sla_op(kand, doel, 480, None):
                print(f"    Commons-zoektreffer: {kand['titel']} [{kand['licentie']}]")
                return kand
    return None


# ---------------------------------------------------------------- vormen

def zoek_vorm(termen: list[str], doel: Path) -> dict | None:
    staand_reserve: list[dict] = []
    gezien: set[str] = set()
    for term in termen:
        for p in commons_zoek(term, 960, 30):
            if p["title"] in gezien:
                continue
            gezien.add(p["title"])
            kand = kandidaat_info(p)
            if not kand or kand["breedte"] < 800:
                continue
            if kand["breedte"] <= kand["hoogte"]:
                staand_reserve.append(kand)
                continue
            if download_en_sla_op(kand, doel, None, 960):
                print(f"    zoekterm '{term}': {kand['titel']} [{kand['licentie']}]")
                return kand
    for kand in staand_reserve:
        if download_en_sla_op(kand, doel, None, 960):
            print(f"    (staande reserve) {kand['titel']} [{kand['licentie']}]")
            return kand
    return None


def probeer_voorkeur(bestand: str, doel: Path, soort: str) -> dict | None:
    for p in commons_imageinfo(VOORKEUR.get(bestand, []), 960):
        kand = kandidaat_info(p)
        if not kand:
            print(f"    voorkeur {p['title']} afgekeurd (licentie/bestandstype)")
            continue
        ok = download_en_sla_op(kand, doel, None, 960) if soort == "vorm" \
            else download_en_sla_op(kand, doel, 480, None)
        if ok:
            print(f"    voorkeur: {kand['titel']} [{kand['licentie']}]")
            return kand
    return None


# ---------------------------------------------------------------- YAML & HTML

def lees_yaml() -> list[dict]:
    if not YAML_PAD.exists():
        return []
    data = yaml.safe_load(YAML_PAD.read_text(encoding="utf-8")) or {}
    return list(data.get("fotos") or [])


def schrijf_yaml(fotos: list[dict]) -> None:
    data = {
        "meta": {"omschrijving": "Herkomst en licenties van de foto's; gegenereerd door scripts/haal_fotos.py."},
        "fotos": fotos,
    }
    YAML_PAD.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000, default_style=None),
        encoding="utf-8",
    )


def _rij(f: dict) -> str:
    e = html.escape
    lic = e(f.get("licentie") or "")
    if f.get("licentie_url"):
        lic = f'<a href="{e(f["licentie_url"])}" rel="license noopener">{lic}</a>'
    return (
        "<li>"
        f'<img src="assets/{e(f["bestand"])}" alt="" loading="lazy" height="72">'
        "<div>"
        f'<strong>{e(f.get("onderwerp", ""))}</strong><br>'
        f'<span class="meta">Maker: {e(f.get("maker", ""))} &middot; Licentie: {lic} &middot; '
        f'<a href="{e(f.get("bron", ""))}" rel="noopener">bron</a></span>'
        "</div></li>"
    )


def schrijf_html(fotos: list[dict]) -> None:
    vormen = [f for f in fotos if f["bestand"].startswith("vormen/")]
    soorten = sorted((f for f in fotos if f["bestand"].startswith("soorten/")), key=lambda f: f["onderwerp"].lower())
    vormen.sort(key=lambda f: f["onderwerp"].lower())
    lijst = lambda fs: "\n".join(_rij(f) for f in fs) or "<li>Nog geen foto's.</li>"  # noqa: E731
    pagina = f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Beeldverantwoording – Beplantingswijzer</title>
<style>
  body {{ margin: 0; background: #f7f6f1; color: #222;
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    line-height: 1.5; }}
  main {{ max-width: 860px; margin: 0 auto; padding: 24px 16px 48px; }}
  h1, h2 {{ color: #1d5c3f; }}
  h1 {{ margin-top: 8px; }}
  a {{ color: #1d5c3f; }}
  ul {{ list-style: none; padding: 0; }}
  li {{ display: flex; gap: 14px; align-items: center; padding: 8px 0; border-bottom: 1px solid #e3e1d8; }}
  li img {{ height: 72px; width: auto; max-width: 128px; object-fit: cover; border-radius: 4px; flex: none; background: #e3e1d8; }}
  .meta {{ font-size: 0.9em; color: #555; }}
  .terug {{ display: inline-block; margin-bottom: 8px; }}
</style>
</head>
<body>
<main>
<a class="terug" href="/">&larr; Terug naar Beplantingswijzer</a>
<h1>Beeldverantwoording</h1>
<p>De foto's op Beplantingswijzer komen uit open collecties zoals Wikimedia Commons. We gebruiken
alleen beelden die in het publieke domein vallen of vrijgegeven zijn onder een Creative
Commons-licentie (CC0, CC BY of CC BY-SA). Hieronder staat per foto wie hem gemaakt heeft, onder
welke licentie hij beschikbaar is en waar het origineel te vinden is. De foto's zijn voor gebruik
op deze site verkleind.</p>
<h2>Landschapselementen</h2>
<ul>
{lijst(vormen)}
</ul>
<h2>Soorten</h2>
<ul>
{lijst(soorten)}
</ul>
</main>
</body>
</html>
"""
    HTML_PAD.write_text(pagina, encoding="utf-8")


# ---------------------------------------------------------------- hoofdprogramma

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--overschrijf", action="store_true", help="bestaande foto's opnieuw ophalen")
    ap.add_argument("--alleen-html", action="store_true", help="alleen de HTML-pagina opnieuw genereren")
    args = ap.parse_args()

    bestaand = {f["bestand"]: f for f in lees_yaml()}
    if args.alleen_html:
        schrijf_html(list(bestaand.values()))
        print(f"HTML geschreven: {HTML_PAD}")
        return 0

    taken = [(f"vormen/{vid}.jpg", naam, ("vorm", termen)) for vid, (naam, termen) in VORMEN.items()]
    taken += [(f"soorten/{slug_van(o)}.jpg", o, ("soort", None)) for o in SOORTEN]

    resultaat: list[dict] = []
    ontbrekend: list[tuple[str, str]] = []
    for bestand, onderwerp, (soort, termen) in taken:
        doel = ASSETS / bestand
        if doel.exists() and not args.overschrijf:
            if bestand in bestaand:
                resultaat.append(bestaand[bestand])
                print(f"= {bestand} bestaat al; overgeslagen")
                continue
            print(f"! {bestand} bestaat maar heeft geen verantwoording; opnieuw ophalen")
        print(f"- {onderwerp} -> {bestand}")
        kand = None
        reden = "geen foto met toegestane licentie gevonden"
        try:
            kand = probeer_voorkeur(bestand, doel, soort)
            if not kand and bestand in NIET_VRIJ_ZOEKEN:
                reden = NIET_VRIJ_ZOEKEN[bestand]
            elif not kand:
                kand = zoek_vorm(termen, doel) if soort == "vorm" else zoek_soort(onderwerp, doel)
        except Exception as e:  # noqa: BLE001
            print(f"    fout: {e}")
            kand = None
        if kand:
            resultaat.append(entry(bestand, onderwerp, kand))
        else:
            ontbrekend.append((bestand, reden))
            print("    GEEN bruikbare foto gevonden")
            if bestand in bestaand and doel.exists():
                resultaat.append(bestaand[bestand])
        schrijf_yaml(resultaat)  # tussentijds bewaren

    schrijf_yaml(resultaat)
    schrijf_html(resultaat)
    print(f"\nKlaar: {len(resultaat)} foto's verantwoord in {YAML_PAD}")
    print(f"HTML: {HTML_PAD}")
    if ontbrekend:
        print("Ontbrekend:")
        for b, reden in ontbrekend:
            print(f"  {b}: {reden}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
