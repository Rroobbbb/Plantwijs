"""Provincie en gemeente bij een punt, plus de provinciale landschapsorganisatie.

Waarom
------
De kennislaag (context_descriptions.yaml, maatregelen.yaml) is landelijk, maar
veel zinnen en enkele beplantingsvormen zijn streekgebonden: een vlechtheg
hoort bij het Maasdal, een houtkade bij het westelijke veenweidegebied, en de
zin over de Langbroekerwetering hoort alleen in Utrecht thuis. Daarvoor moet
de API weten in welke provincie (en gemeente) het punt ligt.

Bron: het publieke reverse-endpoint van de PDOK Locatieserver, zonder sleutel:

    https://api.pdok.nl/bzk/locatieserver/search/v3_1/reverse
        ?lat=<lat>&lon=<lon>&type=gemeente&rows=1
        &fl=gemeentenaam,provincienaam,provincieafkorting

Het gemeente-document bevat de provincienaam, dus één aanroep levert beide.
Zoals overal geldt: elke fout (time-out, HTTP, JSON) levert stilletjes None op
— één kapotte bron mag nooit een 500 geven.

De officiële provincienaam kan afwijken van de gangbare ABN-naam ("Fryslân");
wij normaliseren naar een vast klein-geschreven id (zie `PROVINCIE_IDS`) en
tonen de naam uit content/provincies.yaml.
"""

from __future__ import annotations

import os
import threading
import unicodedata
from functools import lru_cache
from typing import Any, Dict, Optional

import requests
import yaml

from ..config import CONTENT_DIR, HEADERS

LOCATIESERVER_REVERSE = "https://api.pdok.nl/bzk/locatieserver/search/v3_1/reverse"
TIMEOUT_S = 6

PROVINCIES_YAML_PATH = os.path.join(CONTENT_DIR, "provincies.yaml")

# Vaste id's; dit zijn ook de waarden die content/*.yaml in `provincies:`-lijsten
# gebruikt. "Fryslân" (officiële naam) valt op "friesland".
PROVINCIE_IDS = (
    "drenthe", "flevoland", "friesland", "gelderland", "groningen", "limburg",
    "noord-brabant", "noord-holland", "overijssel", "utrecht", "zeeland",
    "zuid-holland",
)

_ALIAS = {
    "fryslan": "friesland",
}


def _strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s)
                   if not unicodedata.combining(c))


def provincie_id(naam: Any) -> Optional[str]:
    """Normaliseer een provincienaam naar het vaste id, of None.

    "Gelderland" → "gelderland", "Fryslân" → "friesland",
    "Noord-Brabant" → "noord-brabant". Alles wat geen provincie is ⇒ None.
    """
    s = _strip_accents(str(naam or "").strip().lower())
    s = " ".join(s.split()).replace(" ", "-")
    s = _ALIAS.get(s, s)
    return s if s in PROVINCIE_IDS else None


@lru_cache(maxsize=4096)
def _reverse_cached(lat4: float, lon4: float) -> Optional[Dict[str, str]]:
    url = (f"{LOCATIESERVER_REVERSE}?lat={lat4}&lon={lon4}"
           "&type=gemeente&rows=1&fl=gemeentenaam,provincienaam,provincieafkorting")
    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT_S)
        r.raise_for_status()
        docs = ((r.json() or {}).get("response") or {}).get("docs") or []
    except Exception as e:
        print("[PROVINCIE] reverse-lookup faalde voor", lat4, lon4, "→", e)
        return None
    if not docs or not isinstance(docs[0], dict):
        return None
    doc = docs[0]
    gemeente = " ".join(str(doc.get("gemeentenaam") or "").split())
    prov_raw = " ".join(str(doc.get("provincienaam") or "").split())
    pid = provincie_id(prov_raw)
    if not pid and not gemeente:
        return None
    return {"gemeente": gemeente, "provincie_raw": prov_raw, "provincie_id": pid or ""}


def provincie_from_point(lat: float, lon: float) -> Optional[Dict[str, str]]:
    """`{"gemeente": "Duiven", "provincie_id": "gelderland", "provincie_raw": "Gelderland"}`.

    None bij een punt buiten Nederland of een bronfout. Coördinaten worden op
    vier decimalen (~11 m) afgerond zodat de lru-cache herhaalde kaartkliks in
    dezelfde buurt niet opnieuw opvraagt.
    """
    try:
        return _reverse_cached(round(float(lat), 4), round(float(lon), 4))
    except (TypeError, ValueError):
        return None


# ───────────────────── content/provincies.yaml (organisaties per provincie)
_CACHE: Dict[str, Any] = {"data": None, "mtime": None, "path": None}
_LOCK = threading.Lock()


def _read_yaml(path: str) -> Dict[str, dict]:
    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    out: Dict[str, dict] = {}
    for p in raw.get("provincies") or []:
        if not isinstance(p, dict):
            continue
        pid = str(p.get("id") or "").strip().lower()
        if pid not in PROVINCIE_IDS:
            continue
        org = p.get("organisatie") or {}
        out[pid] = {
            "id": pid,
            "naam": " ".join(str(p.get("naam") or "").split()) or pid.title(),
            "organisatie": {
                "naam": " ".join(str(org.get("naam") or "").split()),
                "url": str(org.get("url") or "").strip(),
            } if isinstance(org, dict) and (org.get("naam") or org.get("url")) else None,
        }
    return out


def _data() -> Dict[str, dict]:
    path = PROVINCIES_YAML_PATH
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        mtime = None
    if _CACHE["data"] is not None and _CACHE["mtime"] == mtime and _CACHE["path"] == path:
        return _CACHE["data"]
    with _LOCK:
        if _CACHE["data"] is not None and _CACHE["mtime"] == mtime and _CACHE["path"] == path:
            return _CACHE["data"]
        data: Dict[str, dict] = {}
        if mtime is None:
            print(f"[PROVINCIE] ontbreekt: {path}")
        else:
            try:
                data = _read_yaml(path)
            except Exception as e:  # kapotte YAML mag de API nooit slopen
                print("[PROVINCIE] fout bij laden:", e)
                data = {}
        _CACHE.update({"data": data, "mtime": mtime, "path": path})
    return _CACHE["data"]


def reload_cache() -> None:
    with _LOCK:
        _CACHE.update({"data": None, "mtime": None, "path": None})


def provincie_info(pid: Optional[str]) -> Optional[dict]:
    """De YAML-entry (naam + organisatie) voor een provincie-id, of None."""
    if not pid:
        return None
    return _data().get(str(pid).strip().lower())


def provincie_blok(lat: float, lon: float) -> Optional[dict]:
    """Het blok `provincie` voor /advies/geo, of None als de lookup niets gaf.

    Vorm: `{"naam": "Gelderland", "id": "gelderland", "gemeente": "Duiven",
            "organisatie": {"naam": ..., "url": ...} | None}`.
    """
    punt = provincie_from_point(lat, lon)
    if not punt:
        return None
    pid = punt.get("provincie_id") or None
    info = provincie_info(pid)
    naam = (info or {}).get("naam") or punt.get("provincie_raw") or ""
    blok = {
        "id": pid,
        "naam": naam,
        "gemeente": punt.get("gemeente") or None,
        "organisatie": (info or {}).get("organisatie"),
    }
    if not (blok["naam"] or blok["gemeente"]):
        return None
    return blok
