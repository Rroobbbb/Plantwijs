"""Beplantingsplan-routes: /api/plan en /api/plan/vormen.

Bewust eenvoudige GET's (geen POST/JSON-body): zo is een plan deelbaar als
URL en direct bruikbaar voor AI-agents, in lijn met /advies/geo.
"""

from __future__ import annotations

from typing import List, Optional, Tuple

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse, PlainTextResponse

from ..services.plan import bereken, beschikbaar, invoer_opties, parse_keuzes, plan_markdown

router = APIRouter(tags=["plan"])


@router.get(
    "/api/plan/vormen",
    summary="Welke beplantingsvormen kun je in een plan opnemen, en met welke invoer",
)
def plan_vormen():
    """Invoeropties voor de planner: per vorm eenheid, label en grenzen."""
    return JSONResponse({"beschikbaar": beschikbaar(), "vormen": invoer_opties()})


@router.get(
    "/api/plan",
    summary="Beplantingsplan voor gekozen vormen en hoeveelheden",
    description=(
        "Geef één of meer `vorm`-parameters op als `<vorm-id>:<hoeveelheid>`, "
        "bijvoorbeeld `?vorm=houtsingel:100&vorm=knotbomen:300&vorm=poel:150`. "
        "De eenheid per vorm (meter, m² of stuks) staat in /api/plan/vormen. "
        "Het antwoord bevat per vorm het aantal benodigde planten, de verdeling "
        "over passende soorten, plantmateriaal, plantperiode, aanleg- en "
        "beheeradvies, plus een gezamenlijke `bestellijst`. Met het optionele, "
        "herhaalbare `kies=<vorm-id>:<soortslug>,<soortslug>` beperk je per vorm "
        "de soorten (slug = Latijnse naam, bijv. `kies=knotbomen:salix-alba`); "
        "vormen met `soortkeuze: een` (zoals knotbomen of een laan) rekenen "
        "standaard met één soort. Met `format=md` komt hetzelfde plan terug "
        "als leesbaar Markdown-document."
    ),
    responses={
        200: {"content": {"application/json": {}, "text/markdown": {}}},
        422: {"description": "geen geldige vorm-parameters"},
    },
)
def plan(
    vorm: List[str] = Query(
        default=[],
        description="Herhaalbaar: `<vorm-id>:<hoeveelheid>`, bijv. `houtsingel:100`."),
    kies: List[str] = Query(
        default=[],
        description=("Optioneel, herhaalbaar: `<vorm-id>:<soortslug>,<soortslug>` — "
                     "beperk de soorten van een vorm, bijv. `knotbomen:salix-alba`.")),
    format: Optional[str] = Query("json", description="`json` (standaard) of `md`."),
):
    items: List[Tuple[str, str]] = []
    for ruw in vorm:
        vid, _, hoeveelheid = str(ruw or "").partition(":")
        if vid.strip():
            items.append((vid.strip(), hoeveelheid.strip() or "0"))
    if not items:
        return JSONResponse(
            {
                "error": "vormen_ontbreken",
                "detail": ("Geef minstens één vorm op als vorm=<id>:<hoeveelheid>, "
                           "bijvoorbeeld /api/plan?vorm=houtsingel:100. "
                           "De vorm-id's staan in /api/plan/vormen."),
            },
            status_code=422,
        )

    resultaat = bereken(items, keuzes=parse_keuzes(kies))
    fmt = str(format or "json").strip().lower()
    if fmt in ("md", "markdown"):
        return PlainTextResponse(plan_markdown(resultaat),
                                 media_type="text/markdown; charset=utf-8")
    return JSONResponse(resultaat)
