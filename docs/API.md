# Beplantingswijzer API-contract (v4)

*Productnaam: Beplantingswijzer (voorheen PlantWijs); de technische pakketnaam `plantwijs` en de repo-naam blijven ongewijzigd.*

Alle endpoints zijn GET. Bestaande endpoints en hun parameters/velden blijven ongewijzigd; alles onder "NIEUW" is additief. Frontend (WP3) bouwt tegen dít contract; backend (WP1/2b/4) implementeert het exact.

## GET /api/plants
Query: `q`, `toon_inheems`, `toon_ingeburgerd`, `toon_exoot` (bool), `exclude_invasief` (bool, default true), `licht` (multi: schaduw|halfschaduw|zon), `vocht` (multi: zeer droog|droog|vochtig|nat|zeer nat), `bodem` (multi: zand|klei|leem|veen), `beplantingstype` (multi: boom|heester), `sort`, `desc`.

Response: `{ "count": int, "items": [ { "naam", "wetenschappelijke_naam", "beplantingstype", "status_nl", "invasief", "standplaats_licht", "vocht", "bodem"?, "grondsoorten", "hoogte", "breedte", "winterhardheidszone", ... } ] }`

Sinds dec 2026 additief per item (leeg waar onbekend; bron: content/soortkenmerken.yaml uit De Landschapswijzer LEU 2021, cultivars erven van de basissoort): `elementen` (vorm-ids/termen, " / "-gescheiden), `bloeitijd`, `verdraagt` (afzetten/knotten/snoeien/scheren/leivorm), `eetbaar` (ja/nee/leeg), `eetbaar_toelichting`. Eerder al additief: `nederlandse_naam`, `indigeniteit`, `ellenberg_*`.

## GET /advies/geo
Query: `lat`, `lon` (verplicht) + dezelfde status/invasief-params als /api/plants.

Response (bestaande velden ongewijzigd):
```jsonc
{
  "fgr": "Hogere zandgronden",        // of "Onbekend"
  "bodem": "zand",                     // gecanoniseerd (zand|klei|leem|veen) of ruwe naam
  "bodem_detail": "Petgaten",          // ruwe bodemkaart-term als die afwijkt van `bodem`, anders null
  "bodem_bron": "BRO Bodemkaart WMS",
  "gt_code": "VIo",                    // Gt-code of null
  "vocht": "droog",                    // vochtklasse of null
  "vocht_bron": "BRO Gt/GLG WMS",
  "ahn": "12.34",                      // hoogte in m (string, 2 dec) of null
  "ahn_bron": "PDOK AHN WMS (DTM 0.5m)",
  "gmm": "Dekzandrug",                // omschrijving landvorm of null
  "gmm_bron": "BRO Geomorfologische kaart (GMM) WMS",
  "nsn": "Droog zandlandschap — ...",  // NSN/BKNSN-label of null
  "advies": [ /* plantenrijen, zelfde vorm als /api/plants items */ ],
  "elapsed_ms": 1234,

  // ── NIEUW (additief) ──
  "landschap": {                       // per categorie een verhaal of null
    "fgr":   { "titel": str, "ontstaan": str, "versterken": [str], "bron": str },
    "nsn":   { ... } | null,
    "gmm":   { ... } | null,
    "bodem": { ... } | null,
    "vocht": { ... } | null
  },
  "wortelbare_diepte": {
    "klasse": "matig", "band_cm": "60-100",
    "indicatie": str, "toelichting": str
  } | null,
  "aanbevolen_beplanting": [
    { "id": "houtwal",                 // vorm-id (additief, dec 2026): koppelt
                                       //  de vormfoto's en de planner-rekenregels
      "vorm": "Houtwal", "omschrijving": str, "waarom_hier": str, "voorbeeldsoorten": [str] }
  ],
  // ── NIEUW 3 dec 2026 (additief): vormen die nét buiten de top-5 vallen
  //    maar wél passen (score ≥ 3, nooit uitgesloten op vocht of streek).
  //    Zo blijft bv. de hoogstamboomgaard zichtbaar in een rivierkom.
  "ook_passend": [ { /* zelfde vorm als aanbevolen_beplanting */ } ],
  "bronnen_status": { "fgr": "ok|leeg|fout", "bodem": "...", "gwt": "...", "ahn": "...", "gmm": "...", "nsn": "ok|leeg|fout|ontbreekt" },

  // ── NIEUW dec 2026 (additief) ──
  "stad_dorp": {                      // alleen gevuld op bebouwde locaties (FGR "Niet indeelbaar"
    "titel": str, "intro": str,       //  of NSN "Antropogeen Element"; Noordzee uitgezonderd), anders null
    "waarden": [ { "titel": str, "tekst": str } ],
    "keuzecriteria": [str], "planttips": [str],
    "doorverwijzing": str,            // één neutrale regel; nooit subsidie-inhoud
    "bron": str,
    "soortsuggesties": [ { "naam", "wetenschappelijke_naam", "hoogte", "standplaats_licht", "bloeitijd"? } ]
  } | null,

  // ── NIEUW 3 dec 2026 (additief): provincie-localisatie ──
  "provincie": {                      // PDOK Locatieserver reverse (gemeente-doc);
    "id": "gelderland",               //  null als de lookup niets gaf
    "naam": "Gelderland",             // ABN-naam uit content/provincies.yaml ("Fryslân" → "Friesland")
    "gemeente": "Duiven",
    "organisatie": {                  // provinciale landschapsorganisatie — neutrale
      "naam": "Stichting Landschapsbeheer Gelderland",   // doorverwijzing, nooit subsidie-info
      "url": "https://slgelderland.nl"
    } | null
  } | null
}
```

De provincie stuurt bovendien drie dingen in de bestaande velden (zie
`content/README.md`, kopje *regionaal*):
- `landschap.*.ontstaan`/`versterken` krijgen de regionale zinnen van die
  provincie erbij (zonder provincie: alleen de landelijke tekst);
- `aanbevolen_beplanting[*].omschrijving` idem per vorm;
- streekgebonden vormen (`past_bij.provincies` in `content/maatregelen.yaml`,
  zoals vlechtheg, houtkade en graft) doen alleen mee in hun eigen provincies —
  hard en fail-closed (provincie onbekend ⇒ vorm doet niet mee).

Gt→vochtklasse volgt sinds 3 dec 2026 het o/d-achtervoegsel (WUR/BRO-klassen):
VIo ⇒ `vochtig`, VId/VIIo ⇒ `droog`, VIId/VIII ⇒ `zeer droog`. Bebouwde punten
hebben in de Gt-kaart vaak geen waarde; `vocht` is daar null.

## GET /api/context  (NIEUW)
Query: `category` (fgr|nsn|gmm|bodem|vocht), `value` (ruwe kaartwaarde),
optioneel `provincie` (id of naam, bijv. `gelderland`) voor de regionale zinnen.
Response: `{ "titel", "ontstaan", "versterken": [], "bron" }` of `404 {"error":"not_found"}`.

## GET /api/plan en /api/plan/vormen  (NIEUW 3 dec 2026)
De beplantingsplan-maker: van "dit past hier" naar "dit ga ik aanleggen".

- `GET /api/plan/vormen` → `{ "beschikbaar": bool, "vormen": [ { "id", "naam",
  "eenheid" (m|m2|stuks), "eenheid_label", "invoer_label", "standaard", "min",
  "max", "advies_only" } ] }` — de invoervelden voor de planner, in
  catalogusvolgorde.
- `GET /api/plan?vorm=<id>:<hoeveelheid>&vorm=…&format=json|md` → per vorm het
  aantal benodigde planten (ceil; lijnvormen: lengte/plantafstand × rijen,
  vlakken: oppervlakte/rasterafstand² of × dichtheid, stuks: het aantal zelf),
  de verdeling over de voorbeeldsoorten, plantmateriaal, plantperiode, aanleg-
  en beheeradvies en de bron per vorm; plus `totaal_planten`, `bestellijst`
  (alle soorten over alle vormen opgeteld: `[{soort, aantal}]`),
  `overgeslagen` (onbekende id's) en `disclaimer`. Zonder geldige
  `vorm`-parameters: 422.
- Sinds 4 dec 2026 per vorm additief: `soortkeuze` (`een` = traditioneel één
  soort per element, bv. een knotbomenrij of laan — de eerste voorbeeldsoort
  is dan de standaard; `mix` = mengen is de bedoeling),
  `soortkeuze_toelichting`, `alle_soorten` (de volledige voorbeeldlijst, voor
  het wisselen in de planner), `aanleg_stappen` (genummerde stappen) en
  `meer_lezen` (`[{titel, url}]`, geverifieerde informatiebladen). Het veld
  `beheer` bevat de uitgebreide beheertekst uit de rekenregels, met de korte
  onderhoud-regel uit maatregelen.yaml als terugval.
- Optioneel, herhaalbaar: `kies=<vorm-id>:<soortslug>[,<soortslug>…]` — beperk
  de soorten van een vorm (slug = Latijnse naam, kleine letters en
  koppeltekens, bv. `kies=knotbomen:salix-alba`). Met `=<aantal>` per slug
  (bv. `kies=elzensingel:alnus-glutinosa=100,prunus-padus=8`) neemt de
  server de aantallen van de gebruiker letterlijk over — de planner stuurt
  dat zo door, zodat rapport en scherm identiek rekenen; `totaal_planten` en
  `bestellijst` volgen dan de werkelijke aantallen en de weergave meldt
  "(advies: N)" bij afwijking. Zonder aantallen wordt gelijk verdeeld
  (grootste-restmethode); mixpercentages uit de rekenregels gelden alleen
  bij de volledige voorbeeldset.
- Per vorm additief veld `menging` (alleen zinvol bij `soortkeuze: een`):
  `vervangend` = extra soorten wisselen elkaar af op de plantplekken
  (knotbomenrij, laan, heg — het totaal blijft het rekenaantal);
  `aanvullend` = de hoofdsoort blijft de rij zelf en houdt het volledige
  rekenaantal, extra soorten zijn bijmenging of ondergroei die erbíj komt
  (elzensingel: de hoofdsoort doet altijd mee en is niet uit te zetten).
- Rekenregels: `content/plan_regels.yaml`, per vorm geverifieerd (LEU
  Landschapswijzer, SLG-informatiebladen, Landschapsbeheer Groningen,
  Landschap Overijssel). Vormen zonder onderbouwde aantallen (poel, griend,
  rietzoom, oever, bloemrijke zoom, houtkade, graft, vlechtheg) zijn
  `advies_only`: wel aanleg- en beheeradvies, geen aantallen.

## GET /advies/pdf  (NIEUW)
Query: zelfde als /advies/geo, plus optioneel `licht`/`vocht`/`bodem`/`beplantingstype` filters.
Response: `application/pdf` (attachment `beplantingswijzer_rapport.pdf`). Zolang WP4 niet klaar is: `501 {"error":"pdf_nog_niet_beschikbaar"}`.

Sinds 3 dec 2026 ook optioneel, herhaalbaar: `vorm=<id>:<hoeveelheid>` (zelfde
notatie als /api/plan). Dan wordt het rapport een volledig **erfadvies**: de
sectie "Jouw beplantingsplan" (aantallen per soort, plantmateriaal,
plantperiode, aanleg en beheer) komt tussen "Wat kun jij doen" en de
soortenlijst te staan. De webplanner linkt hier rechtstreeks naartoe, en de
PDF-knop onder "Meenemen" stuurt het laatst berekende plan automatisch mee.
Sinds 4 dec 2026 gaat ook de soortkeuze mee (`kies=…`, zie /api/plan), zodat
het rapport exact rekent wat de planner op het scherm toont, en sluit de
plansectie af met het kader "Bestellijst — alles samen" (alle soorten over
alle vormen opgeteld plus het totaal).
Met plan heet het document en het bestand `beplantingswijzer_erfadvies.pdf`;
zonder plan blijft het `beplantingswijzer_rapport.pdf`. Elk rapport opent met
het kader "In het kort" (plek, landschap, bodem/vocht, wortelruimte, beste
vormen en — indien aanwezig — het plan in één regel). Vormfoto's in de
plansectie komen uit `static/assets/vormen/` en dragen de naamsvermelding uit
`content/fotoverantwoording.yaml`; zonder die verantwoording wordt een foto
niet gebruikt.

## GET /export/csv en /export/xlsx
Ongewijzigd; zelfde query-params als /api/plants.

## GET /api/wms_meta
Ongewijzigd: `{ fgr|bodem|gt|ghg|glg|ahn|gmm: { "url", "layer", "title" } }` — frontend bouwt hiermee de WMS-overlays.

## GET /api/health  (NIEUW)
`{ "ok": true, "dataset": { "rows": int, "source": str }, "nsn": { "status": "ok|index_bouwt|ontbreekt" }, "pdf_beschikbaar": bool, "versie": str }`

`pdf_beschikbaar` is true zodra de server `services.report` kan importeren (reportlab + Pillow aanwezig). De frontend zet hiermee de PDF-knop aan of uit; er wordt geen testrequest op /advies/pdf meer gedaan.

## AI-toegang (WP6, additief)
- `/advies/geo` accepteert `adres=` als alternatief voor `lat`/`lon` (server-side geocoding, PDOK Locatieserver `free`-endpoint, beste match). Response krijgt extra veld `"locatie": { "adres_gevonden": str|null, "lat": float, "lon": float }`. Geen match ⇒ `404 {"error":"adres_niet_gevonden"}`.
- `/advies/geo?...&format=md` ⇒ `text/markdown; charset=utf-8`: volledig rapport in secties (Jouw plek / Jouw landschap / Wortelruimte / Wat kun jij doen / Passende soorten als tabel, max 40 rijen + verwijzing naar `/export/csv`). `format=json` (default) ongewijzigd.
- Rapporten (`format=md` en `/advies/pdf`) volgen zonder `toon_*`-parameters de standaardkeuze van de website: inheems + ingeburgerd aan, exoot uit. Expliciete `toon_*` winnen. `format=json` en `/api/plants` blijven ongewijzigd: niets meegegeven = alles tonen. Beide rapporten vermelden het toegepaste statusfilter.
- `GET /llms.txt` — plain text: wat de site is, welke URL's een agent gebruikt, voorbeelden. `GET /robots.txt` — sta AI-crawlers expliciet toe. `GET /sitemap.xml` — minimaal (/, /llms.txt, /docs).
- OpenAPI (`/openapi.json`, `/docs`) met nette NL-omschrijvingen per endpoint.

## Gedragsafspraken
- Elke PDOK-bron die faalt of leeg is ⇒ veld `null` + `bronnen_status` zegt waarom; nooit een 500 door één kapotte bron.
- `/advies/geo` kan bij allereerste NSN-indexbouw lang duren; daarna < ~3 s. Frontend toont skeleton/progresmelding.
- Alle teksten NL; `Cache-Control: no-store` op HTML, normale caching op /static assets.
