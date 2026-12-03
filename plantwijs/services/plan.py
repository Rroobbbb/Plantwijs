"""Beplantingsplan-maker: van gekozen vormen + hoeveelheden naar een concreet plan.

De gebruiker kiest beplantingsvormen uit zijn advies en geeft per vorm een
hoeveelheid op (meters lijn, vierkante meters vlak of aantal stuks). Deze
service rekent daar een plan van:

- aantal planten (ceil, dus ruim genoeg besteld);
- verdeling over de voorbeeldsoorten van de vorm (gelijk verdeeld, tenzij de
  rekenregels een `mix` met percentages geven);
- plantmateriaal, plantperiode en aanleginstructie uit `content/plan_regels.yaml`;
- beheeradvies uit `content/maatregelen.yaml` (veld `onderhoud`).

Rekenregels staan in `content/plan_regels.yaml` (geverifieerd per vorm, met
bron). Een vorm zonder regels is niet berekenbaar; een vorm met `advies_only`
krijgt wél de aanlegtekst maar geen aantallen (bijvoorbeeld een poel: daar
komen oever- en waterplanten vanzelf).

Berekening per eenheid:
- `m`   : ceil(lengte / plantafstand_m) × rijen (rijen standaard 1);
- `m2`  : ceil(oppervlakte / plantafstand_m²), of ceil(oppervlakte × planten_per_m2);
- `stuks`: het opgegeven aantal zelf.
"""

from __future__ import annotations

import math
import os
import threading
from typing import Any, Dict, List, Optional, Sequence, Tuple

import yaml

from ..config import CONTENT_DIR
from .advies import _eerste_zin
from .advies import _vormen as _maatregel_vormen

PLAN_YAML_PATH = os.path.join(CONTENT_DIR, "plan_regels.yaml")

EENHEID_LABEL = {"m": "meter", "m2": "m²", "stuks": "stuks"}

# Harde grenzen als een regel geen eigen min/max geeft.
ABSOLUUT_MIN = 1.0
ABSOLUUT_MAX = 100000.0

_CACHE: Dict[str, Any] = {"data": None, "mtime": None, "path": None}
_LOCK = threading.Lock()


def _tekst(v: Any) -> str:
    return " ".join(str(v if v is not None else "").split())


def _getal(v: Any) -> Optional[float]:
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) and f > 0 else None


def _lees_regels(path: str) -> Dict[str, dict]:
    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    uit: Dict[str, dict] = {}
    meta = raw.get("meta") or {}
    for r in raw.get("vormen") or []:
        if not isinstance(r, dict):
            continue
        vid = _tekst(r.get("id")).lower()
        eenheid = _tekst(r.get("eenheid")).lower()
        if not vid or eenheid not in EENHEID_LABEL:
            continue
        mix = r.get("mix") if isinstance(r.get("mix"), dict) else None
        uit[vid] = {
            "id": vid,
            "eenheid": eenheid,
            "invoer_label": _tekst(r.get("invoer_label")),
            "standaard": _getal(r.get("standaard")),
            "min": _getal(r.get("min")) or ABSOLUUT_MIN,
            "max": _getal(r.get("max")) or ABSOLUUT_MAX,
            "rijen": int(_getal(r.get("rijen")) or 1),
            "plantafstand_m": _getal(r.get("plantafstand_m")),
            "planten_per_m2": _getal(r.get("planten_per_m2")),
            "advies_only": bool(r.get("advies_only")),
            "mix": {_tekst(k): _getal(v) for k, v in (mix or {}).items()
                    if _tekst(k) and _getal(v)},
            "materiaal": _tekst(r.get("materiaal")),
            "plantperiode": _tekst(r.get("plantperiode")),
            "aanleg": _tekst(r.get("aanleg")),
            "bron": _tekst(r.get("bron")),
        }
    uit["_meta"] = {"disclaimer": _tekst(meta.get("disclaimer"))}
    return uit


def _regels() -> Dict[str, dict]:
    path = PLAN_YAML_PATH
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        mtime = None
    if _CACHE["data"] is not None and _CACHE["mtime"] == mtime and _CACHE["path"] == path:
        return _CACHE["data"]
    with _LOCK:
        if _CACHE["data"] is not None and _CACHE["mtime"] == mtime and _CACHE["path"] == path:
            return _CACHE["data"]
        data: Dict[str, dict] = {"_meta": {"disclaimer": ""}}
        if mtime is None:
            print(f"[PLAN] ontbreekt: {path}")
        else:
            try:
                data = _lees_regels(path)
            except Exception as e:  # kapotte YAML mag de API nooit slopen
                print("[PLAN] fout bij laden:", e)
        _CACHE.update({"data": data, "mtime": mtime, "path": path})
    return _CACHE["data"]


def reload_cache() -> None:
    with _LOCK:
        _CACHE.update({"data": None, "mtime": None, "path": None})


def _maatregel(vid: str) -> Optional[dict]:
    for v in _maatregel_vormen():
        if _tekst(v.get("id")).lower() == vid:
            return v
    return None


# ───────────────────── invoeropties voor de wizard
def invoer_opties() -> List[dict]:
    """Per berekenbare/adviseerbare vorm de invoervelden voor de planner.

    Volgorde = volgorde in maatregelen.yaml (zelfde als het advies).
    """
    regels = _regels()
    uit: List[dict] = []
    for v in _maatregel_vormen():
        vid = _tekst(v.get("id")).lower()
        r = regels.get(vid)
        if not r:
            continue
        uit.append({
            "id": vid,
            "naam": _tekst(v.get("naam")) or vid,
            # Eén herkenbare zin bij het plaatje in de planner.
            "kort": _eerste_zin(v.get("omschrijving")),
            "eenheid": r["eenheid"],
            "eenheid_label": EENHEID_LABEL[r["eenheid"]],
            "invoer_label": r["invoer_label"] or f"hoeveelheid in {EENHEID_LABEL[r['eenheid']]}",
            "standaard": r["standaard"],
            "min": r["min"],
            "max": r["max"],
            "advies_only": r["advies_only"],
        })
    return uit


# ───────────────────── berekening
def _aantal_planten(r: dict, hoeveelheid: float) -> Optional[int]:
    if r["advies_only"]:
        return None
    if r["eenheid"] == "stuks":
        return int(math.ceil(hoeveelheid))
    if r["eenheid"] == "m" and r["plantafstand_m"]:
        return int(math.ceil(hoeveelheid / r["plantafstand_m"])) * max(1, r["rijen"])
    if r["eenheid"] == "m2":
        if r["planten_per_m2"]:
            return int(math.ceil(hoeveelheid * r["planten_per_m2"]))
        if r["plantafstand_m"]:
            return int(math.ceil(hoeveelheid / (r["plantafstand_m"] ** 2)))
    return None


def _soortverdeling(vorm: dict, r: dict, totaal: Optional[int]) -> List[dict]:
    """Verdeel het totaal over de voorbeeldsoorten (mix-percentages of gelijk)."""
    soorten = [_tekst(s) for s in (vorm.get("voorbeeldsoorten") or []) if _tekst(s)]
    if not soorten or not totaal:
        return []
    mix: Dict[str, float] = r.get("mix") or {}
    if mix and all(s in soorten for s in mix):
        som = sum(mix.values())
        rest_soorten = [s for s in soorten if s not in mix]
        rest_pct = max(0.0, 100.0 - som)
        verdeling: List[Tuple[str, float]] = [
            (s, mix[s] * (100.0 / som if som > 100.0 else 1.0)) for s in soorten if s in mix]
        if rest_soorten and rest_pct > 0:
            verdeling += [(s, rest_pct / len(rest_soorten)) for s in rest_soorten]
        # grootste-rest-methode: floors + restpunten naar de grootste fracties,
        # zodat de hoofdsoort zijn percentage houdt en de som exact klopt
        ruw = [(s, totaal * pct / 100.0) for s, pct in verdeling]
        aantallen = [(s, int(f)) for s, f in ruw]
        over = totaal - sum(a for _s, a in aantallen)
        orde = sorted(range(len(ruw)), key=lambda i: ruw[i][1] - int(ruw[i][1]),
                      reverse=True)
        for i in orde[:max(0, over)]:
            s, a = aantallen[i]
            aantallen[i] = (s, a + 1)
    else:
        basis, rest = divmod(totaal, len(soorten))
        aantallen = [(s, basis + (1 if i < rest else 0)) for i, s in enumerate(soorten)]
    return [{"soort": s, "aantal": a} for s, a in aantallen if a > 0]


def bereken(items: Sequence[Tuple[str, float]]) -> dict:
    """Het beplantingsplan voor een lijst (vorm-id, hoeveelheid)-paren.

    Onbekende of niet-berekenbare vorm-id's komen in `overgeslagen`; de rest
    van het plan gaat gewoon door (zelfde afspraak als elders: nooit alles
    laten klappen op één fout element).
    """
    regels = _regels()
    plan_vormen: List[dict] = []
    overgeslagen: List[str] = []
    totaal_planten = 0

    for ruw_id, ruw_hoeveelheid in items:
        vid = _tekst(ruw_id).lower()
        r = regels.get(vid)
        vorm = _maatregel(vid)
        hoeveelheid = _getal(ruw_hoeveelheid)
        if not r or not vorm or hoeveelheid is None:
            if vid:
                overgeslagen.append(vid)
            continue
        hoeveelheid = min(max(hoeveelheid, r["min"]), r["max"])
        aantal = _aantal_planten(r, hoeveelheid)
        if aantal is not None:
            totaal_planten += aantal
        plan_vormen.append({
            "id": vid,
            "vorm": _tekst(vorm.get("naam")) or vid,
            "eenheid": r["eenheid"],
            "eenheid_label": EENHEID_LABEL[r["eenheid"]],
            "hoeveelheid": hoeveelheid,
            "advies_only": r["advies_only"],
            "aantal_planten": aantal,
            "soorten": _soortverdeling(vorm, r, aantal),
            "materiaal": r["materiaal"],
            "plantperiode": r["plantperiode"],
            "aanleg": r["aanleg"],
            "beheer": _tekst(vorm.get("onderhoud")),
            "bron": r["bron"],
        })

    return {
        "vormen": plan_vormen,
        "totaal_planten": totaal_planten,
        "overgeslagen": overgeslagen,
        "disclaimer": (_regels().get("_meta") or {}).get("disclaimer") or (
            "Indicatieve aantallen; controleer de regels van gemeente en "
            "waterschap voordat je plant."),
    }


def beschikbaar() -> bool:
    """Is er een bruikbaar rekenregel-bestand? (Voor de UI-knop en /api/health.)"""
    return any(k for k in _regels() if k != "_meta")


# ───────────────────── markdown-weergave
def _fmt_hoeveelheid(v: dict) -> str:
    h = v["hoeveelheid"]
    getal = f"{h:.0f}" if float(h).is_integer() else f"{h:.1f}"
    return f"{getal} {v['eenheid_label']}"


def plan_markdown(plan: dict) -> str:
    regels: List[str] = ["# Jouw beplantingsplan", ""]
    vormen = plan.get("vormen") or []
    if not vormen:
        regels += ["Er is geen plan te maken: geen van de gekozen vormen heeft rekenregels.", ""]
        return "\n".join(regels)
    for v in vormen:
        regels += [f"## {v['vorm']} — {_fmt_hoeveelheid(v)}", ""]
        if v["aantal_planten"]:
            regels += [f"**Benodigde planten:** {v['aantal_planten']}", ""]
            for s in v["soorten"]:
                regels.append(f"- {s['soort']}: {s['aantal']}")
            regels.append("")
        if v["materiaal"]:
            regels += [f"**Plantmateriaal:** {v['materiaal']}", ""]
        if v["plantperiode"]:
            regels += [f"**Wanneer planten:** {v['plantperiode']}", ""]
        if v["aanleg"]:
            regels += [f"**Aanleg:** {v['aanleg']}", ""]
        if v["beheer"]:
            regels += [f"**Beheer:** {v['beheer']}", ""]
        if v["bron"]:
            regels += [f"*Bron: {v['bron']}*", ""]
    if plan.get("totaal_planten"):
        regels += [f"**Totaal benodigde planten: {plan['totaal_planten']}**", ""]
    if plan.get("overgeslagen"):
        regels += [f"Overgeslagen (geen rekenregels): {', '.join(plan['overgeslagen'])}", ""]
    regels += [plan.get("disclaimer") or "", ""]
    return "\n".join(regels)
