"""Kennislaag samenvoegen tot de additieve velden van /advies/geo.

Levert de blokken `landschap`, `wortelbare_diepte` en `aanbevolen_beplanting`
uit docs/API.md. De inhoud komt uit `content/`:

- `context_descriptions.yaml` via `services.context` (landschapsverhalen);
- `wortelbare_diepte.yaml`   via `services.wortel`   (wortelruimte);
- `maatregelen.yaml`         (catalogus beplantingsvormen);
- `stad_dorp.yaml`           (blok `stad_dorp` voor bebouwde plekken, zie `stad_dorp()`).

Scoring van de beplantingsvormen
--------------------------------
Elke vorm heeft in `maatregelen.yaml` een `past_bij` met per categorie
(fgr, nsn, vocht, bodem) een lijst id's uit `context_descriptions.yaml`.
De score van een vorm is de gewogen som van de categorieën waarvan het
gematchte entry-id in die lijst voorkomt (zie `_WEGING`: nsn 3, vocht 2,
fgr 1, bodem 1 — specifieker weegt zwaarder). Vormen met score 0 vallen af;
de rest wordt op score gesorteerd (bij gelijke score telt de volgorde in
het bestand) en afgekapt op vijf.

Blijven er minder dan drie vormen over, dan wordt aangevuld met de meest
**generieke** vormen. Generiek = de vorm die de minste eisen stelt: eerst het
aantal categorieën zonder beperking (lege of ontbrekende lijst betekent
volgens het bestand "geen beperking"), daarna het totale aantal genoemde
waarden, daarna de volgorde in het bestand. Voor de huidige catalogus levert
dat achtereenvolgens: bloemrijke zoom en mantel, houtsingel of erfsingel en
bomenrij of laan — vormen die in vrijwel elk Nederlands landschap kunnen.

Vocht weegt zwaarder dan de andere categorieën
----------------------------------------------
Een vorm die om nat land vraagt hoort niet op een droge stuwwal, ook al klopt
de rest. Daarom geldt bovenop de score:

1. **Uitsluiten.** Heeft een vorm een `past_bij.vocht` én is de vochtklasse van
   de locatie bekend én staat die klasse niet in de lijst, dan valt de vorm af.
   Zo verdwijnt de elzensingel van een droge plek, ook als fgr en bodem wel
   matchen. Blijven er daardoor minder dan `MIN_VORMEN` over, dan wordt pas in
   laatste instantie alsnog met de meest generieke — ook conflicterende —
   vormen aangevuld; het advies bevat liever een iets minder passende vorm dan
   niets (zie `aanbevolen_beplanting_voor_ids`).
2. **Lager rangschikken.** Is de vochtklasse onbekend, dan sluiten we niets uit,
   maar komen vormen mét een vochtvoorkeur bij gelijke score achter vormen
   zónder vochtvoorkeur: hun claim is hier immers niet te controleren. In de
   huidige catalogus noemt elke vorm een vochtvoorkeur, dus die tie-break
   verandert daar (nog) niets; hij is er voor vormen die dat later niet doen.

Streekgebonden vormen (`past_bij.provincies`)
---------------------------------------------
Sommige vormen zijn zo streekgebonden dat kaartlagen alleen niet genoeg zijn:
een vlechtheg hoort bij het Maasdal, niet bij elke rivierkom in Nederland.
Zo'n vorm noemt in `past_bij.provincies` de provincies waar hij thuishoort.
De regel is hard en fail-closed: staat de provincie van de locatie niet in de
lijst — of is de provincie onbekend (reverse-lookup mislukt) — dan doet de
vorm niet mee, ook niet als generieke aanvuller. Liever een gemiste vlechtheg
bij een PDOK-storing dan een vlechtheg in Duiven.

Regionale omschrijvingen (`regionaal`)
--------------------------------------
Een vorm kan per provincie een extra zin bij de omschrijving hebben
(`regionaal: [{provincies: [...], omschrijving: "..."}]`). Die wordt alleen
aangeplakt als de locatie in zo'n provincie ligt; de landelijke omschrijving
noemt geen streken meer alsof ze overal gelden.
"""

from __future__ import annotations

import os
import re
import threading
from typing import Any, Dict, List, Optional, Tuple

import yaml

from ..config import CONTENT_DIR
from . import context as ctx
from . import wortel

MAATREGELEN_YAML_PATH = os.path.join(CONTENT_DIR, "maatregelen.yaml")

# Categorieën die meetellen bij de score (de volgorde bepaalt alleen de
# opsomming in `waarom_hier`, niet de score zelf).
SCORE_CATEGORIEEN = ("fgr", "nsn", "bodem", "vocht")

# Hoe een gematchte titel in `waarom_hier` wordt genoemd.
_LABEL_VORM = {"vocht": "de vochtklasse {}"}

MAX_VORMEN = 5
MIN_VORMEN = 3

# "Past hier ook": álle vormen buiten de top-5 die serieus passen (minimaal
# fgr + vocht of een vergelijkbare dubbele treffer) en nergens op zijn
# uitgesloten. Zo ziet een bewoner in een rivierkom dat een hoogstamboomgaard,
# knipheg of struweelhaag ook kan, ook al horen de natte komvormen bovenaan.
# De regel is generiek en geldt op elke locatie; de limiet is alleen een
# bovengrens voor de gekte (de catalogus telt 20 vormen).
MAX_OOK_PASSEND = 12
OOK_PASSEND_MIN_SCORE = 3

_CACHE: Dict[str, Any] = {"data": None, "mtime": None, "path": None}
_LOCK = threading.Lock()


# ───────────────────── maatregelen laden + cachen
def _vormen() -> List[dict]:
    path = MAATREGELEN_YAML_PATH
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        mtime = None

    if _CACHE["data"] is not None and _CACHE["mtime"] == mtime and _CACHE["path"] == path:
        return _CACHE["data"]

    with _LOCK:
        if _CACHE["data"] is not None and _CACHE["mtime"] == mtime and _CACHE["path"] == path:
            return _CACHE["data"]
        vormen: List[dict] = []
        if mtime is None:
            print(f"[MAATREGELEN] ontbreekt: {path}")
        else:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    raw = yaml.safe_load(f) or {}
                vormen = [v for v in (raw.get("vormen") or []) if isinstance(v, dict)]
            except Exception as e:
                print("[MAATREGELEN] fout bij laden:", e)
                vormen = []
        _CACHE.update({"data": vormen, "mtime": mtime, "path": path})
    return _CACHE["data"]


def reload_cache() -> None:
    with _LOCK:
        _CACHE.update({"data": None, "mtime": None, "path": None})


# ───────────────────── helpers
def _lijst(v: Any) -> List[str]:
    if not v:
        return []
    if isinstance(v, (list, tuple)):
        return [str(x).strip() for x in v if str(x or "").strip()]
    return [str(v).strip()]


def _eerste_zin(tekst: Any) -> str:
    t = " ".join(str(tekst or "").split())
    if not t:
        return ""
    m = re.search(r"^.*?[.!?](?=\s|$)", t)
    return (m.group(0) if m else t).strip()


def _opsomming(delen: List[str]) -> str:
    delen = [d for d in delen if d]
    if not delen:
        return ""
    if len(delen) == 1:
        return delen[0]
    return ", ".join(delen[:-1]) + " en " + delen[-1]


def _genericiteit(vorm: dict) -> Tuple[int, int]:
    """(aantal categorieën zonder beperking, totaal aantal genoemde waarden)."""
    past = vorm.get("past_bij") or {}
    vrij = 0
    totaal = 0
    for cat in SCORE_CATEGORIEEN:
        waarden = _lijst(past.get(cat))
        if not waarden:
            vrij += 1
        totaal += len(waarden)
    return vrij, totaal


def _vocht_eis(vorm: dict) -> List[str]:
    """De vochtklassen (entry-id's) waar deze vorm om vraagt; leeg = geen eis."""
    return [str(x).strip() for x in _lijst((vorm.get("past_bij") or {}).get("vocht"))]


def _vocht_bekend(ids: Dict[str, Optional[str]]) -> bool:
    eid = ids.get("vocht")
    return bool(eid) and eid != "onbekend"


def _vocht_conflict(vorm: dict, ids: Dict[str, Optional[str]]) -> bool:
    """Sluit deze vorm de vochtklasse van de locatie uit?

    Alleen waar als de vorm een vochtvoorkeur heeft, de vochtklasse van de
    locatie bekend is en die klasse er niet bij staat.
    """
    eis = _vocht_eis(vorm)
    if not eis or not _vocht_bekend(ids):
        return False
    return ids.get("vocht") not in eis


def _vocht_rangorde(vorm: dict, ids: Dict[str, Optional[str]]) -> int:
    """Tie-break bij onbekend vocht: 1 voor vormen mét een vochtvoorkeur."""
    if _vocht_bekend(ids):
        return 0
    return 1 if _vocht_eis(vorm) else 0


def _provincie_eis(vorm: dict) -> List[str]:
    """De provincie-id's waartoe deze vorm beperkt is; leeg = heel Nederland."""
    return [ctx.norm_provincie(p)
            for p in _lijst((vorm.get("past_bij") or {}).get("provincies"))]


def _provincie_conflict(vorm: dict, provincie: Any) -> bool:
    """Hard en fail-closed: vorm beperkt tot provincies waar dit punt niet ligt.

    Ook waar als de provincie van de locatie onbekend is: een streekgebonden
    vorm wordt nooit zonder bewijs aanbevolen.
    """
    eis = [p for p in _provincie_eis(vorm) if p]
    if not eis:
        return False
    pid = ctx.norm_provincie(provincie)
    return not pid or pid not in eis


def _regionaal_omschrijving(vorm: dict, provincie: Any) -> str:
    """De extra omschrijvingszin(nen) voor de provincie van de locatie."""
    pid = ctx.norm_provincie(provincie)
    if not pid:
        return ""
    delen: List[str] = []
    for r in vorm.get("regionaal") or []:
        if not isinstance(r, dict):
            continue
        provincies = [ctx.norm_provincie(p) for p in _lijst(r.get("provincies"))]
        if pid in provincies:
            t = " ".join(str(r.get("omschrijving") or "").split())
            if t:
                delen.append(t)
    return " ".join(delen)


# Treffers wegen naar zeggingskracht: NSN is de meest specifieke kaartlaag
# (48 klassen) en vocht de meest onderscheidende standplaatsfactor; fgr en
# bodem zijn grofmazig. Zonder weging verdringen brede allemansvriend-vormen
# de kenmerkende vorm (bv. klein bosje boven elzensingel in een nat beekdal).
_WEGING = {"nsn": 3, "vocht": 2, "fgr": 1, "bodem": 1}


def _score(vorm: dict, ids: Dict[str, Optional[str]]) -> Tuple[int, List[str]]:
    """Gewogen score + de categorieën die de treffer opleverden."""
    past = vorm.get("past_bij") or {}
    treffers: List[str] = []
    score = 0
    for cat in SCORE_CATEGORIEEN:
        eid = ids.get(cat)
        if not eid or eid == "onbekend":
            continue
        if eid in [str(x).strip() for x in _lijst(past.get(cat))]:
            treffers.append(cat)
            score += _WEGING[cat]
    return score, treffers


def _label(cat: str, eid: Optional[str]) -> str:
    e = ctx.entry_by_id(cat, eid) if eid else None
    titel = ((e or {}).get("titel") or "").strip()
    if not titel:
        return ""
    return _LABEL_VORM.get(cat, "{}").format(titel[0].lower() + titel[1:])


def _waarom_hier(vorm: dict, treffers: List[str], ids: Dict[str, Optional[str]]) -> str:
    labels = [_label(cat, ids.get(cat)) for cat in SCORE_CATEGORIEEN if cat in treffers]
    labels = [l for l in labels if l]
    bio = _eerste_zin(vorm.get("biodiversiteit"))
    if labels:
        kop = f"Sluit aan op {_opsomming(labels)}."
    else:
        kop = ("Deze vorm stelt weinig eisen aan de standplaats en past in vrijwel "
               "elk Nederlands landschap.")
    return " ".join(p for p in (kop, bio) if p)


def _vorm_naar_advies(
    vorm: dict,
    treffers: List[str],
    ids: Dict[str, Optional[str]],
    provincie: Any = None,
) -> dict:
    omschrijving = " ".join(str(vorm.get("omschrijving") or "").split())
    regionaal = _regionaal_omschrijving(vorm, provincie)
    if regionaal:
        omschrijving = f"{omschrijving} {regionaal}".strip()
    return {
        "vorm": str(vorm.get("naam") or vorm.get("id") or "").strip(),
        "omschrijving": omschrijving,
        "waarom_hier": _waarom_hier(vorm, treffers, ids),
        "voorbeeldsoorten": _lijst(vorm.get("voorbeeldsoorten")),
    }


# ───────────────────── publieke API
def aanbevolen_beplanting(
    fgr: Any = None,
    nsn: Any = None,
    vocht: Any = None,
    bodem: Any = None,
    provincie: Any = None,
) -> List[dict]:
    """Passende beplantingsvormen voor deze locatie (max 5, minimaal 3)."""
    ids = {
        "fgr": ctx.entry_id("fgr", fgr),
        "nsn": ctx.entry_id("nsn", nsn),
        "vocht": ctx.entry_id("vocht", vocht),
        "bodem": ctx.entry_id("bodem", bodem),
    }
    return aanbevolen_beplanting_voor_ids(ids, provincie=provincie)


def _rangschik(
    ids: Dict[str, Optional[str]],
    provincie: Any = None,
) -> Tuple[List[Tuple[dict, List[str]]], List[Tuple[dict, List[str]]]]:
    """(top-vormen, past-hier-ook) voor deze locatie, als (vorm, treffers)-paren."""
    vormen = _vormen()
    if not vormen:
        return [], []

    # Vocht-conflicten mogen in uiterste nood als aanvuller terugkomen;
    # provincie-conflicten nooit (streekgebonden vorm buiten zijn streek).
    vocht_conflict = {i: _vocht_conflict(v, ids) for i, v in enumerate(vormen)}
    buiten_streek = {i: _provincie_conflict(v, provincie) for i, v in enumerate(vormen)}

    gescoord: List[Tuple[int, int, int, dict, List[str]]] = []
    for i, v in enumerate(vormen):
        if vocht_conflict[i] or buiten_streek[i]:
            continue  # vraagt om ander vocht of een andere streek dan deze plek
        score, treffers = _score(v, ids)
        if score > 0:
            gescoord.append((score, _vocht_rangorde(v, ids), i, v, treffers))
    # score desc, dan vormen zonder onbewezen vochtclaim, dan bestandsvolgorde
    gescoord.sort(key=lambda t: (-t[0], t[1], t[2]))

    gekozen = [(v, tr) for _s, _r, _i, v, tr in gescoord[:MAX_VORMEN]]

    if len(gekozen) < MIN_VORMEN:
        gekozen_ids = {v.get("id") for v, _ in gekozen}
        generiek = sorted(
            enumerate(vormen),
            key=lambda t: (-_genericiteit(t[1])[0], -_genericiteit(t[1])[1], t[0]),
        )
        # Eerst de generieke vormen die niet met het vocht botsen; alleen als er
        # dan nog te weinig zijn, mogen de vocht-conflicterende alsnog aanvullen.
        for negeer_conflict in (False, True):
            for i, v in generiek:
                if len(gekozen) >= MIN_VORMEN:
                    break
                if v.get("id") in gekozen_ids:
                    continue
                if buiten_streek[i]:
                    continue
                if vocht_conflict[i] and not negeer_conflict:
                    continue
                gekozen.append((v, []))
                gekozen_ids.add(v.get("id"))

    # "Past hier ook": de volgende vormen met een serieuze score, nooit
    # uitgesloten of al gekozen.
    al_gekozen = {v.get("id") for v, _ in gekozen}
    ook: List[Tuple[dict, List[str]]] = []
    for s, _r, _i, v, tr in gescoord[MAX_VORMEN:]:
        if s < OOK_PASSEND_MIN_SCORE:
            break  # gesorteerd aflopend, dus de rest is ook te laag
        if v.get("id") in al_gekozen:
            continue
        ook.append((v, tr))
        if len(ook) >= MAX_OOK_PASSEND:
            break
    return gekozen, ook


def aanbevolen_beplanting_voor_ids(
    ids: Dict[str, Optional[str]],
    provincie: Any = None,
) -> List[dict]:
    gekozen, _ook = _rangschik(ids, provincie=provincie)
    return [_vorm_naar_advies(v, tr, ids, provincie=provincie) for v, tr in gekozen]


def ook_passend_voor_ids(
    ids: Dict[str, Optional[str]],
    provincie: Any = None,
) -> List[dict]:
    """De "past hier ook"-lijst, in dezelfde vorm als het hoofdadvies."""
    _gekozen, ook = _rangschik(ids, provincie=provincie)
    return [_vorm_naar_advies(v, tr, ids, provincie=provincie) for v, tr in ook]


def landschap(
    fgr: Any = None,
    nsn: Any = None,
    gmm: Any = None,
    bodem: Any = None,
    vocht: Any = None,
    provincie: Any = None,
) -> Dict[str, Optional[dict]]:
    """Per categorie het landschapsverhaal (of null), gelokaliseerd per provincie."""
    waarden = {"fgr": fgr, "nsn": nsn, "gmm": gmm, "bodem": bodem, "vocht": vocht}
    return {cat: ctx.beschrijf(cat, waarden.get(cat), provincie=provincie)
            for cat in ctx.CATEGORIEEN}


def verrijk_advies(
    fgr: Any = None,
    nsn: Any = None,
    gmm: Any = None,
    bodem: Any = None,
    vocht: Any = None,
    gt_code: Any = None,
    provincie: Any = None,
) -> Dict[str, Any]:
    """De additieve kennislaag-velden van /advies/geo.

    `provincie` (naam of id) lokaliseert de landschapsverhalen en de
    beplantingsvormen; None betekent landelijke teksten en geen
    streekgebonden vormen.

    Returns:
        `{"landschap": {...}, "wortelbare_diepte": {...}|None,
          "aanbevolen_beplanting": [...]}`
    """
    ids = {
        "fgr": ctx.entry_id("fgr", fgr),
        "nsn": ctx.entry_id("nsn", nsn),
        "vocht": ctx.entry_id("vocht", vocht),
        "bodem": ctx.entry_id("bodem", bodem),
    }
    gekozen, ook = _rangschik(ids, provincie=provincie)
    return {
        "landschap": landschap(fgr=fgr, nsn=nsn, gmm=gmm, bodem=bodem, vocht=vocht,
                               provincie=provincie),
        "wortelbare_diepte": wortel.bepaal(bodem=bodem, gt_code=gt_code, nsn=nsn),
        "aanbevolen_beplanting": [
            _vorm_naar_advies(v, tr, ids, provincie=provincie) for v, tr in gekozen],
        "ook_passend": [
            _vorm_naar_advies(v, tr, ids, provincie=provincie) for v, tr in ook],
    }


# ───────────────────── stad en dorp (U4)
#
# Op een bebouwde plek zien de kaartlagen geen natuurlijk landschap meer: FGR
# geeft "Niet indeelbaar" en/of NSN "Antropogeen Element". Dan voegt
# /advies/geo het blok `stad_dorp` toe met advies voor groen in tuin, straat
# en buurt (content/stad_dorp.yaml) plus een korte lijst soorten die in een
# kleinere tuin passen. Op niet-bebouwde plekken is het blok null.

STAD_DORP_YAML_PATH = os.path.join(CONTENT_DIR, "stad_dorp.yaml")

# Entry-id's uit context_descriptions.yaml die "bebouwd" betekenen.
BEBOUWD_IDS = {"fgr": ("fgr_niet_ingedeeld",), "nsn": ("antropogeen_element",)}

# `fgr_niet_ingedeeld` dekt ook de open zee; daar hoort geen tuinadvies bij.
_FGR_GEEN_BEBOUWING = ("noordzee",)

MAX_SOORTSUGGESTIES = 8
MAX_HOOGTE_KLEINE_TUIN_M = 12.0
# Een boom of grote heester: lager dan dit is eerder onderbeplanting.
MIN_HOOGTE_KLEINE_TUIN_M = 3.0

# De kolom `invasief` is in de huidige dataset leeg; deze houtige soorten
# gelden in Nederland als invasief (NVWA/Naturalis-veldgids 2022; hemelboom
# staat bovendien op de EU-Unielijst) en adviseren we daarom nooit, ook al
# zijn ze ingeburgerd. Defensief ruim gehouden voor het geval de statuskolom
# in een toekomstige dataset verandert.
_INVASIEF_BEKEND = {
    "prunus serotina",          # Amerikaanse vogelkers
    "rhododendron ponticum",    # Pontische rododendron
    "amelanchier lamarckii",    # Amerikaans krentenboompje
    "robinia pseudoacacia",     # Robinia
    "quercus rubra",            # Amerikaanse eik
    "ailanthus altissima",      # hemelboom (EU-Unielijst)
    "rosa rugosa",              # rimpelroos
    "prunus laurocerasus",      # laurierkers
    "buddleja davidii",         # vlinderstruik
    "rhus typhina",             # azijnboom
    "cornus sericea",           # Canadese kornoelje
    "mahonia aquifolium",       # mahonie
    "berberis aquifolium",      # mahonie (synoniem)
}

_STAD_CACHE: Dict[str, Any] = {"data": None, "mtime": None, "path": None}
_STAD_LOCK = threading.Lock()


def _stad_dorp_tekst(v: Any) -> str:
    return " ".join(str(v or "").split())


def _stad_dorp_lijst(v: Any) -> List[Any]:
    """Lijst met strings of {titel, tekst}-objecten; lege items vallen weg."""
    if not isinstance(v, (list, tuple)):
        return []
    out: List[Any] = []
    for x in v:
        if isinstance(x, dict):
            titel = _stad_dorp_tekst(x.get("titel"))
            tekst = _stad_dorp_tekst(x.get("tekst"))
            if titel or tekst:
                out.append({"titel": titel, "tekst": tekst})
        else:
            t = _stad_dorp_tekst(x)
            if t:
                out.append(t)
    return out


def _lees_stad_dorp(path: str) -> Optional[dict]:
    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    if not isinstance(raw, dict):
        return None
    blok = {
        "titel": _stad_dorp_tekst(raw.get("titel")) or "Groen in stad en dorp",
        "intro": _stad_dorp_tekst(raw.get("intro")),
        "waarden": _stad_dorp_lijst(raw.get("waarden")),
        "keuzecriteria": _stad_dorp_lijst(raw.get("keuzecriteria")),
        "planttips": _stad_dorp_lijst(raw.get("planttips")),
        "doorverwijzing": _stad_dorp_tekst(raw.get("doorverwijzing")),
        "bron": _stad_dorp_tekst(raw.get("bron")),
    }
    if not (blok["intro"] or blok["waarden"] or blok["keuzecriteria"] or blok["planttips"]):
        return None
    return blok


def _stad_dorp_content() -> Optional[dict]:
    """De (gecachete) inhoud van stad_dorp.yaml; None bij ontbreken of fout."""
    path = STAD_DORP_YAML_PATH
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        mtime = None

    def _geldig() -> bool:
        return (_STAD_CACHE["path"] == path and _STAD_CACHE["mtime"] == mtime
                and _STAD_CACHE["data"] is not None)

    if _geldig():
        return _STAD_CACHE["data"] or None

    with _STAD_LOCK:
        if _geldig():
            return _STAD_CACHE["data"] or None
        data: Any = {}
        if mtime is None:
            print(f"[STAD_DORP] ontbreekt: {path}")
        else:
            try:
                data = _lees_stad_dorp(path) or {}
            except Exception as e:  # kapotte YAML mag de API nooit slopen
                print("[STAD_DORP] fout bij laden:", e)
                data = {}
        # {} = "geladen, maar niets bruikbaars" (wel gecachet), None = nooit geladen
        _STAD_CACHE.update({"data": data, "mtime": mtime, "path": path})
    return _STAD_CACHE["data"] or None


def reload_stad_dorp_cache() -> None:
    with _STAD_LOCK:
        _STAD_CACHE.update({"data": None, "mtime": None, "path": None})


def is_bebouwd(fgr: Any = None, nsn: Any = None) -> bool:
    """Ligt deze plek in bebouwd gebied volgens de kaartlagen?

    Waar als FGR op de niet-indeelbaar-entry uitkomt of NSN op de
    antropogeen-entry (via `context.entry_id`, dus dezelfde matching als de
    landschapsverhalen). Een lege kaartwaarde telt niet mee: die valt op de
    fallback-entry, niet op een bebouwd-entry. Open zee is geen bebouwing.
    """
    try:
        if fgr not in (None, "") and ctx.entry_id("fgr", fgr) in BEBOUWD_IDS["fgr"]:
            if ctx.norm(fgr) not in _FGR_GEEN_BEBOUWING:
                return True
        if nsn not in (None, "") and ctx.entry_id("nsn", nsn) in BEBOUWD_IDS["nsn"]:
            return True
    except Exception as e:
        print("[STAD_DORP] bebouwd-check faalde:", e)
    return False


_GETAL = re.compile(r"\d+(?:[.,]\d+)?")


def max_hoogte_m(waarde: Any) -> Optional[float]:
    """Maximale hoogte in meters uit een TreeEbb-hoogte als "8 - 12 m".

    Defensief: komma als decimaalteken, "cm" wordt omgerekend, alles wat niet
    te lezen is geeft None.
    """
    s = str(waarde if waarde is not None else "").strip().lower()
    if not s or s in ("nan", "none"):
        return None
    getallen = [float(g.replace(",", ".")) for g in _GETAL.findall(s)]
    if not getallen:
        return None
    hoogste = max(getallen)
    if re.search(r"\d\s*cm\b", s) and not re.search(r"\d\s*m\b", s):
        hoogste = hoogste / 100.0
    return hoogste if hoogste > 0 else None


def _cel(row: Any, kolom: str) -> str:
    try:
        v = row.get(kolom)
    except Exception:
        return ""
    s = str(v if v is not None else "").strip()
    return "" if s.lower() in ("nan", "none") else s


def _is_boomachtig(row: Any) -> bool:
    """Boom of grote solitaire heester (geen bodembedekker of vaste plant)."""
    typen = " ".join(_cel(row, k) for k in (
        "beplantingstypes_boomtypen", "beplantingstype")).lower()
    if not typen:
        return True  # onbekend: de hoogtegrens doet dan het werk
    return "bomen" in typen or "solitair heesters" in typen or "boom" in typen


def soortsuggesties_kleine_tuin(df: Any = None, maximaal: int = MAX_SOORTSUGGESTIES) -> List[dict]:
    """Inheemse/ingeburgerde, niet-invasieve soorten tot ~12 m voor een kleinere tuin.

    Volgorde: inheems vóór ingeburgerd, daarna op naam. Per geslacht één soort,
    zodat de lijst gevarieerd blijft (anders domineren bijvoorbeeld de wilgen).
    """
    if df is None:
        from .dataset import get_df  # lazy: dataset laden is zwaar
        df = get_df()
    if df is None or getattr(df, "empty", True):
        return []

    heeft_bloeitijd = "bloeitijd" in df.columns
    kandidaten: List[Tuple[int, str, dict, str]] = []
    for _, row in df.iterrows():
        status = _cel(row, "status_nl").lower()
        if not status and _cel(row, "inheems").lower() == "ja":
            status = "inheems"
        if status not in ("inheems", "ingeburgerd"):
            continue
        if _cel(row, "invasief").lower() == "ja":
            continue
        wet = _cel(row, "wetenschappelijke_naam")
        wet_norm = " ".join(wet.lower().split()[:2])
        if wet_norm in _INVASIEF_BEKEND:
            continue
        hoogte = _cel(row, "hoogte")
        hmax = max_hoogte_m(hoogte)
        if hmax is None or hmax > MAX_HOOGTE_KLEINE_TUIN_M or hmax < MIN_HOOGTE_KLEINE_TUIN_M:
            continue
        if not _is_boomachtig(row):
            continue
        naam = _cel(row, "nederlandse_naam") or _cel(row, "naam") or wet
        if not naam:
            continue
        item = {
            "naam": naam,
            "wetenschappelijke_naam": wet,
            "hoogte": hoogte,
            "standplaats_licht": _cel(row, "standplaats_licht"),
        }
        if heeft_bloeitijd:
            bloei = _cel(row, "bloeitijd")
            if bloei:
                item["bloeitijd"] = bloei
        geslacht = (wet.split()[0].lower() if wet else naam.lower())
        kandidaten.append((0 if status == "inheems" else 1, naam.lower(), item, geslacht))

    kandidaten.sort(key=lambda t: (t[0], t[1]))
    gekozen: List[dict] = []
    geslachten = set()
    for _s, _n, item, geslacht in kandidaten:
        if geslacht in geslachten:
            continue
        geslachten.add(geslacht)
        gekozen.append(item)
        if len(gekozen) >= maximaal:
            break
    return gekozen


def stad_dorp(fgr: Any = None, nsn: Any = None, df: Any = None) -> Optional[dict]:
    """Het blok `stad_dorp` voor /advies/geo, of None op een niet-bebouwde plek.

    Ontbrekend of kapot content-bestand ⇒ None (nooit een exception).
    """
    if not is_bebouwd(fgr=fgr, nsn=nsn):
        return None
    content = _stad_dorp_content()
    if not content:
        return None
    blok = dict(content)
    for k in ("waarden", "keuzecriteria", "planttips"):
        blok[k] = list(content.get(k) or [])
    try:
        blok["soortsuggesties"] = soortsuggesties_kleine_tuin(df)
    except Exception as e:  # soortenlijst is een extraatje
        print("[STAD_DORP] soortsuggesties faalden:", e)
        blok["soortsuggesties"] = []
    return blok
