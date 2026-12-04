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
import re
import threading
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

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


def soort_slug(naam: Any) -> str:
    """URL-slug van een soortnaam: de Latijnse naam tussen haakjes.

    Zelfde regel als de frontend (static/js/plan.js) en de fotobestanden:
    "Schietwilg (Salix alba)" → "salix-alba". Zonder haakjes slugt de hele
    naam.
    """
    s = _tekst(naam)
    m = re.search(r"\(([^)]+)\)\s*$", s)
    kern = m.group(1) if m else s
    return re.sub(r"(^-|-$)", "", re.sub(r"[^a-z0-9]+", "-", kern.lower()))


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
        # "een" = traditioneel één soort per element (gebruiker kiest er één,
        # de eerste voorbeeldsoort is de standaard); "mix" = mengen is juist
        # de bedoeling. Inhoudelijk bepaald per vorm in plan_regels.yaml.
        soortkeuze = _tekst(r.get("soortkeuze")).lower()
        # Alleen betekenis bij soortkeuze "een": wisselen extra soorten elkaar
        # af op de plantplekken ("vervangend", zoals een knotbomenrij) of
        # komt bijmenging bóven op de hoofdsoort ("aanvullend", zoals de
        # elzensingel — de els blijft de rij zelf).
        menging = _tekst(r.get("menging")).lower()
        meer_lezen = [
            {"titel": _tekst(l.get("titel")), "url": _tekst(l.get("url"))}
            for l in (r.get("meer_lezen") or [])
            if isinstance(l, dict) and _tekst(l.get("titel"))
            and _tekst(l.get("url")).startswith("https://")
        ]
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
            "soortkeuze": soortkeuze if soortkeuze in ("een", "mix") else "mix",
            "menging": menging if menging in ("vervangend", "aanvullend") else "vervangend",
            "soortkeuze_toelichting": _tekst(r.get("soortkeuze_toelichting")),
            "aanleg_stappen": [_tekst(s) for s in (r.get("aanleg_stappen") or [])
                               if _tekst(s)],
            "beheer": _tekst(r.get("beheer")),
            "meer_lezen": meer_lezen,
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
            "soortkeuze": r["soortkeuze"],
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


def _actieve_soorten(vorm: dict, r: dict,
                     keuze: Optional[Sequence[Tuple[str, Optional[int]]]]) -> List[str]:
    """Welke voorbeeldsoorten doen mee in de verdeling.

    - Met een expliciete keuze (slugs van de Latijnse naam): die soorten, in
      catalogusvolgorde; onbekende slugs worden stil genegeerd. Ook bij
      `soortkeuze: een` mag de gebruiker zo bewust afwijken of mengen.
    - Zonder keuze: bij `soortkeuze: een` alleen de eerste (gangbaarste)
      soort als voorstel, anders alle voorbeeldsoorten.
    """
    alle = [_tekst(s) for s in (vorm.get("voorbeeldsoorten") or []) if _tekst(s)]
    if not alle:
        return []
    if keuze:
        gekozen = {s for s, _a in keuze if s}
        actief = [s for s in alle if soort_slug(s) in gekozen]
        if actief:
            # Bij aanvullende menging (elzensingel) blijft de hoofdsoort
            # altijd meedoen: zonder els is het geen elzensingel.
            if (r.get("soortkeuze") == "een" and r.get("menging") == "aanvullend"
                    and alle[0] not in actief):
                actief.insert(0, alle[0])
            return actief
    return alle[:1] if r.get("soortkeuze") == "een" else alle


def _handmatige_aantallen(
    actief: List[str],
    keuze: Optional[Sequence[Tuple[str, Optional[int]]]],
) -> Optional[List[dict]]:
    """De verdeling zoals de gebruiker hem zelf instelde, of None.

    Alleen wanneer élke gekozen soort een aantal meekreeg (slug=aantal)
    nemen we de aantallen letterlijk over; anders rekent de normale
    verdeling. Soorten op 0 vallen weg.
    """
    if not keuze or not actief:
        return None
    per_slug = {s: a for s, a in keuze}
    aantallen: List[dict] = []
    for naam in actief:
        a = per_slug.get(soort_slug(naam))
        if a is None:
            return None
        if a > 0:
            aantallen.append({"soort": naam, "aantal": int(a)})
    return aantallen or None


def _soortverdeling(soorten: List[str], r: dict, totaal: Optional[int],
                    volledige_set: bool) -> List[dict]:
    """Verdeel het totaal over de actieve soorten.

    Mix-percentages uit de rekenregel gelden alleen zolang de volledige
    voorbeeldset meedoet; zodra de gebruiker soorten weglaat of kiest, is een
    gelijke verdeling (grootste rest) de enige eerlijke basis — dezelfde die
    de frontend hanteert, zodat scherm en rapport altijd gelijk optellen.
    """
    if not soorten or not totaal:
        return []
    mix: Dict[str, float] = r.get("mix") or {}
    if volledige_set and mix and all(s in soorten for s in mix):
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


def bereken(items: Sequence[Tuple[str, float]],
            keuzes: Optional[Mapping[str, Sequence[Tuple[str, Optional[int]]]]] = None) -> dict:
    """Het beplantingsplan voor een lijst (vorm-id, hoeveelheid)-paren.

    `keuzes` is optioneel (uit `parse_keuzes`): per vorm-id de soorten die de
    gebruiker in het plan houdt, eventueel met eigen aantallen. Onbekende of
    niet-berekenbare vorm-id's komen in `overgeslagen`; de rest van het plan
    gaat gewoon door (zelfde afspraak als elders: nooit alles laten klappen
    op één fout element).
    """
    regels = _regels()
    keuzes = keuzes or {}
    plan_vormen: List[dict] = []
    overgeslagen: List[str] = []
    totaal_planten = 0
    besteld: Dict[str, int] = {}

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

        alle_soorten = [_tekst(s) for s in (vorm.get("voorbeeldsoorten") or [])
                        if _tekst(s)]
        keuze = keuzes.get(vid)
        actief = _actieve_soorten(vorm, r, keuze)
        # Eigen aantallen van de gebruiker winnen; anders verdelen we zelf.
        verdeling = None if aantal is None else _handmatige_aantallen(actief, keuze)
        if (verdeling is None and aantal is not None and len(actief) > 1
                and r.get("soortkeuze") == "een" and r.get("menging") == "aanvullend"):
            # Aanvullende menging zonder eigen aantallen: de hoofdsoort houdt
            # het volledige rekenaantal (de rij zelf); elke bijsoort start
            # minimaal met 1 en is met `kies=…slug=aantal` op maat te zetten.
            verdeling = ([{"soort": actief[0], "aantal": int(aantal)}]
                         + [{"soort": s, "aantal": 1} for s in actief[1:]])
        if verdeling is None:
            verdeling = _soortverdeling(actief, r, aantal,
                                        volledige_set=len(actief) == len(alle_soorten))
        for s in verdeling:
            besteld[s["soort"]] = besteld.get(s["soort"], 0) + s["aantal"]
        # Het totaal volgt de werkelijke verdeling (incl. eigen aantallen);
        # `aantal_planten` per vorm blijft het rekenadvies.
        if verdeling:
            totaal_planten += sum(s["aantal"] for s in verdeling)
        elif aantal is not None:
            totaal_planten += aantal

        plan_vormen.append({
            "id": vid,
            "vorm": _tekst(vorm.get("naam")) or vid,
            "eenheid": r["eenheid"],
            "eenheid_label": EENHEID_LABEL[r["eenheid"]],
            "hoeveelheid": hoeveelheid,
            "advies_only": r["advies_only"],
            "aantal_planten": aantal,
            "soorten": verdeling,
            "alle_soorten": alle_soorten,
            "soortkeuze": r["soortkeuze"],
            "menging": r["menging"],
            "soortkeuze_toelichting": r["soortkeuze_toelichting"],
            "materiaal": r["materiaal"],
            "plantperiode": r["plantperiode"],
            "aanleg": r["aanleg"],
            "aanleg_stappen": r["aanleg_stappen"],
            # Uitgebreide beheertekst uit de rekenregels wint; anders de
            # korte onderhoud-regel uit maatregelen.yaml.
            "beheer": r["beheer"] or _tekst(vorm.get("onderhoud")),
            "meer_lezen": r["meer_lezen"],
            "bron": r["bron"],
        })

    bestellijst = [{"soort": s, "aantal": n}
                   for s, n in sorted(besteld.items(),
                                      key=lambda t: (-t[1], t[0])) if n > 0]

    return {
        "vormen": plan_vormen,
        "totaal_planten": totaal_planten,
        # Eén overzicht van alles samen: de boodschappenlijst voor de kweker.
        "bestellijst": bestellijst,
        "overgeslagen": overgeslagen,
        "disclaimer": (_regels().get("_meta") or {}).get("disclaimer") or (
            "Indicatieve aantallen; controleer de regels van gemeente en "
            "waterschap voordat je plant."),
    }


def parse_keuzes(ruw: Optional[Sequence[str]]) -> Dict[str, List[Tuple[str, Optional[int]]]]:
    """`kies`-parameters naar een dict vorm-id → [(soortslug, aantal|None)].

    Twee notaties: `<vorm>:<slug>,<slug>` (alleen de soorten; de verdeling
    wordt dan berekend) en `<vorm>:<slug>=<aantal>,<slug>=<aantal>` (de
    aantallen van de gebruiker zelf, zoals met de plus/min-knopjes in de
    planner). Ongeldige of lege stukken worden stil genegeerd; herhaalde
    parameters voor dezelfde vorm worden samengevoegd.
    """
    uit: Dict[str, List[Tuple[str, Optional[int]]]] = {}
    for stuk in ruw or []:
        vid, _, rest = str(stuk or "").partition(":")
        vid = _tekst(vid).lower()
        if not vid:
            continue
        for deel in rest.split(","):
            slug, _, ruw_aantal = deel.strip().lower().partition("=")
            if not slug:
                continue
            aantal: Optional[int] = None
            if ruw_aantal.strip():
                try:
                    aantal = max(0, int(float(ruw_aantal)))
                except (TypeError, ValueError):
                    aantal = None
            lijst = uit.setdefault(vid, [])
            if slug not in [s for s, _a in lijst]:
                lijst.append((slug, aantal))
    return uit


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
        if v.get("soortkeuze_toelichting"):
            regels += [v["soortkeuze_toelichting"], ""]
        if v["aantal_planten"]:
            som = sum(s["aantal"] for s in v["soorten"]) or v["aantal_planten"]
            advies = (f" (advies: {v['aantal_planten']})"
                      if som != v["aantal_planten"] else "")
            regels += [f"**Benodigde planten:** {som}{advies}", ""]
            for s in v["soorten"]:
                regels.append(f"- {s['soort']}: {s['aantal']}")
            regels.append("")
        if v["materiaal"]:
            regels += [f"**Plantmateriaal:** {v['materiaal']}", ""]
        if v["plantperiode"]:
            regels += [f"**Wanneer planten:** {v['plantperiode']}", ""]
        if v.get("aanleg_stappen"):
            regels += ["**Aanleg, stap voor stap:**", ""]
            regels += [f"{i}. {stap}" for i, stap in enumerate(v["aanleg_stappen"], 1)]
            regels.append("")
        elif v["aanleg"]:
            regels += [f"**Aanleg:** {v['aanleg']}", ""]
        if v["beheer"]:
            regels += [f"**Beheer:** {v['beheer']}", ""]
        if v.get("meer_lezen"):
            regels += ["Meer lezen: " + " · ".join(
                f"[{l['titel']}]({l['url']})" for l in v["meer_lezen"]), ""]
        if v["bron"]:
            regels += [f"*Bron: {v['bron']}*", ""]
    if plan.get("bestellijst"):
        regels += ["## Bestellijst (alles samen)", ""]
        for s in plan["bestellijst"]:
            regels.append(f"- {s['aantal']} × {s['soort']}")
        regels.append("")
    if plan.get("totaal_planten"):
        regels += [f"**Totaal benodigde planten: {plan['totaal_planten']}**", ""]
    if plan.get("overgeslagen"):
        regels += [f"Overgeslagen (geen rekenregels): {', '.join(plan['overgeslagen'])}", ""]
    regels += [plan.get("disclaimer") or "", ""]
    return "\n".join(regels)
