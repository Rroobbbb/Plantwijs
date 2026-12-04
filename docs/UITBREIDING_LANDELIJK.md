# Beplantingswijzer — Inspiratie uit "De Landschapswijzer" + plan landelijke dekking

> **Status 3 december 2026: uitgevoerd.** U1 (7 nieuwe vormen, catalogus nu 20), U2 (alle 12
> provincies geverifieerd en verrijkt in drie rondes — zie docs/VERIFICATIE_provincies_*.md),
> U3 (soortkenmerken uit de Landschapswijzer: element-toepassing, bloeitijd, beheer, eetbaarheid),
> U4 (stad-en-dorp-adviesblok incl. rapporten), U6 (tabel-kolommen + 5 gidsartikelen).
> U5 vervallen conform afspraak (subsidie alleen doorverwijzen).
>
> **Avondronde 3 december 2026 — U7, provincie-localisatie** (naar aanleiding van de
> Duiven-klacht: Utrechtse streekzinnen en een vlechtheg in een Gelderse kom):
> elke locatie krijgt nu gemeente + provincie via de PDOK Locatieserver (reverse);
> 39 van de 91 landschapsverhalen hebben hun streekzinnen in `regionaal`-blokken die
> alleen in de eigen provincie verschijnen; streekgebonden vormen (vlechtheg, houtkade,
> graft) zijn hard begrensd met `past_bij.provincies` (fail-closed); Gt VIo/VIIo
> klasseren nu als vochtig/droog volgens de WUR-klassengrenzen (drooggelegde kommen
> kregen daardoor hun natte vormen terug); per provincie één geverifieerde, neutrale
> doorverwijzing naar de landschapsorganisatie (content/provincies.yaml — alle 12
> live gecheckt, o.a. IKL Limburg vervangen door Het Limburgs Landschap); filters
> in de soortenlijst staan in kolommen.
>
> **U8 (zelfde avond) — beplantingsplan-maker + UI-ronde:** veld `ook_passend`
> in /advies/geo ("Past hier ook": score ≥ 3, net buiten de top-5 — zo blijft de
> hoogstamboomgaard zichtbaar in een rivierkom); planner (`/api/plan` +
> `/api/plan/vormen`, sticky knop + wizard in de UI): per gekozen vorm en
> hoeveelheid het aantal planten per soort, plantmateriaal, plantperiode,
> aanleg- en beheeradvies, geverifieerd in content/plan_regels.yaml (LEU, SLG,
> Landschapsbeheer Groningen, Landschap Overijssel; 12 vormen berekenbaar, 8
> alleen-advies), download als Markdown; losse filterchips; versleepbare
> kaart/paneel-scheiding (desktop); soortentabel in een eigen scrollgebied met
> vaste kop; `Cache-Control: no-cache` op /static tegen half-bijgewerkte
> pagina's na een release.
>
> **U8b (vervolgfeedback, zelfde avond):** "Past hier ook" toont nu álle
> passende vormen (cap 5 → 12, open uitgeklapt, compacte kaartjes — ook de
> knip- of scheerheg dus); invasieve soorten altijd weggefilterd en de
> UI-schakelaar weg (voetnoot onder de tabel); planknop als vaste paneelvoet;
> filters als meegroeiende kolommen; planner-wizard met pictogram + korte
> omschrijving per vorm (scripts/maak_vorm_placeholders.py →
> static/assets/vormen/*.svg, placeholders tot er echte foto's zijn); in het
> planresultaat zijn soorten aan/uit te klikken met automatische herverdeling
> (tegels met initialen-fallback, foto's komen in static/assets/soorten/);
> `/advies/pdf?vorm=id:hoeveelheid` maakt van het rapport een volledig
> erfadvies mét beplantingsplan — de knop "Erfadvies-rapport (PDF)" in de
> planner. Testsuite: 384 groen.
>
> **U9 (4 december 2026) — fotoronde, erfadvies-opmaak en één weergave:**
> echte foto's voor alle 20 vormen en 48 voorbeeldsoorten (Wikimedia Commons,
> alleen PD/CC0/CC BY/CC BY-SA; `scripts/haal_fotos.py`, herdraaibaar) met
> volledige naamsvermelding in `content/fotoverantwoording.yaml` en de pagina
> `static/beeldverantwoording.html` (gelinkt in de voettekst); "Past hier ook"
> opgegaan in één weergave — alle passende vormen als gelijke fotokaarten in
> "Wat kun jij doen" (adviesitems hebben nu een `id`-veld); bij onbekende
> vochtklasse (bebouwd gebied: Gt-kaart leeg) zakt de ook-drempel van 3 naar
> 2, zodat bv. de hoogstamboomgaard in een kom zichtbaar blijft; planner-wizard
> herbouwd (fotokaarten, stappenindicator, vaste knoppenvoet, hero-samenvatting,
> soorttegels met foto en Latijnse naam); PDF herontworpen tot erfadvies
> (groene kopband, "In het kort"-samenvatting, vormfoto's mét fotocredit in de
> plansectie, soortverdeling in twee kolommen, totaalkader; bestandsnaam
> `beplantingswijzer_erfadvies.pdf` zodra er een plan in zit) en de
> "PDF-rapport"-knop onder Meenemen stuurt het laatst berekende plan mee;
> invasieve soorten nu écht in de backend gefilterd (de bronkolom bleek leeg:
> `INVASIEF_BEKEND` in services/dataset.py zet de vlag bij het laden, cultivars
> erven mee — Amerikaanse vogelkers en Amerikaanse eik staan niet meer in de
> lijst) en de voetnoot erover is weg; invasief-voetnoot en aparte
> ook-uitklapper verwijderd. Testsuite: 390 groen.
>
> **U10 (4 december 2026, avond) — soortkeuze per vorm, bestellijst en
> verdieping:** per vorm is nu inhoudelijk vastgelegd (`soortkeuze` in
> plan_regels.yaml, bron-gedekt) of je het element met één soort aanplant
> (knotbomenrij, laan, leiboom … — de planner toont dan keuzerondjes, met de
> gangbaarste soort als standaard en een toelichting) of juist mengt
> (houtwal, struweelhaag, hoogstamboomgaard …); `/api/plan` en `/advies/pdf`
> accepteren `kies=<vorm>:<soortslug>` zodat rapport en scherm altijd
> dezelfde soorten rekenen; het plan sluit af met een **bestellijst** (alle
> soorten over alle vormen opgeteld) in wizard, Markdown én PDF; de aanleg-
> en beheerteksten zijn per vorm verdiept (aanleg stap voor stap,
> beheercyclus) met per vorm geverifieerde "meer lezen"-links naar openbare
> informatiebladen (SLG e.a.); scroll-bug gefixt (fantoom-overflow van o.a.
> Leaflets zoomproxy maakte het document scrollbaar — html/body zijn nu
> expliciet niet-scrollbaar, alles scrolt in eigen panelen).
>
> **U11 (5 december 2026) — mengsemantiek, fijnslijpen en downloadmenu:**
> nieuw veld `menging` bij één-soort-vormen: `vervangend` (knotbomen, laan,
> heg, leiboom, solitair — extra soorten wisselen elkaar af op de
> plantplekken) of `aanvullend` (elzensingel — de els blijft de rij zelf met
> het volledige rekenaantal, niet uitzetbaar met "hoofdsoort"-badge; extra
> soorten zijn bijmenging/ondergroei die erbíj komt); per soorttegel
> plus/min-knopjes voor handmatig bijstellen, met "herstel verdeling" en
> "(advies: N)" bij afwijking; `kies=` accepteert aantallen
> (`slug=aantal`) zodat PDF en scherm exact gelijk rekenen; de aparte sectie
> "Meenemen" is vervangen door een compact downloadknopje naast "Kolommen"
> (uitklapmenu: CSV, Excel, PDF-/erfadvies-rapport); foto's groter (3:2 in
> de planner, 16:9 op de advieskaarten, grotere soorttegels) en hard op één
> lijn; misklik-sprong in de wizard gefixt (sr-only vinkje kreeg
> positioneringsanker). Testsuite: 394 groen.
> Nog open: livegang (docs/LIVEGANG.md, actie eigenaar).

*3 december 2026. Aanleiding: De Landschapswijzer (Landschap Erfgoed Utrecht, maart 2021, i.o.v.
Platform Kleine Landschapselementen provincie Utrecht; auteur Hein Pasman) + de vraag of de tool
compleet is voor élke provincie. Analyse op basis van volledige lezing van het rapport (64 p.) en
de huidige kennislaag (13 beplantingsvormen, 91 landschapsteksten, 49 NSN-typen, 1642 soorten).*

## 0. Stand van zaken eerst

- Laatste werk: 11 aug 2026 (31 geverifieerde SEO-artikelen klaargezet, indigeniteit-as in de dataset).
- **De site is nooit live gegaan**: beplantingswijzer.nl toont een GoDaddy-"Launching Soon"-pagina en
  op Render draait niets. De 31 artikelen en de hele tool wachten dus nog steeds op fase 1–3 van
  docs/LIVEGANG.md. Dit blijft stap 0 — alles hieronder wordt pas zichtbaar als dít gebeurt.

## 1. Wat De Landschapswijzer is — en waar wij al sterker zijn

Het rapport is een provinciale publieksgids: 16 landschapselementen (beschrijving, soorten, beheer,
"karakteristiek voor streek X"), een soortengids van ±40 inheemse bomen/struiken (groeiplaats,
bloeitijd, gebruik per element, eetbaarheid, beheer), een hoogstamfruit-hoofdstuk en een hoofdstuk
over bomen in stad en dorp.

Waar wij al verder zijn: wij doen dit **per exacte locatie** (zes kaartlagen + soortfiltering +
wortelbare diepte + rapport), landelijk in plaats van één provincie, met bronverificatie per claim.
Rob's inschatting klopt: zelfde gedachtegoed, maar wij operationaliseren het. Het rapport bevestigt
ook onze kernkeuzes (autochtoon/inheems eerst, gefaseerd beheer, element→landschap-koppeling).

## 2. Wat we uit het rapport overnemen (geprioriteerd)

### A. Nieuwe elementen voor de catalogus (nu 13 vormen)
| Nieuw element | Streek/koppeling | Waarom |
|---|---|---|
| **Houtkade / tiendweg / zuwe** | veenweide (W-Utrecht, Groene Hart, ZH) | In het rapport mét beheer en soorten; klassiek veenweide-element dat wij missen |
| **Poel / veedrinkput** | heel NL, nat (Gt I–IV); in Zeeland als drinkput bekend (NB: een "weel" is een doorbraakkolk, géén drinkput — correctie 3 dec) | Eerste niet-houtige vorm; koppelt perfect aan onze grondwater-data ("jouw plek is nat genoeg voor een poel") |
| **Natuurvriendelijke oever** | overal langs sloten, m.n. veenweide/klei | Laagdrempelig, grote biodiversiteitswinst |
| **Rietzoom/rietlandje** | nat veen/klei | Completeert de natte reeks |
| **Leiboom** | erven + stad/dorp (leilinde als zonwering) | Klein, herkenbaar, past bij stad-en-dorpadvies |
| **Boomgroep** | weiden/landgoederen | Gat tussen solitair en bosje (rapport: ≥3 bomen; >150 m² = bosje) |
| **Vlechtheg / Maasheg** | rivierengebied NB/Limburg (Maasheggen, UNESCO) | Struweelhaag-variant met eigen verhaal en beheer (vlechten) |

### B. Regionale element-varianten als nieuwe as — in ABN (afspraak 3 dec)
Het rapport laat zien wat wij nog niet doen: één element heeft per streek een eigen vorm en
verhaal. Voorstel: de bestaande vormen regionaal inkleuren met korte streekzinnen in gewoon
Nederlands — "in de Friese Wouden zijn elzensingels en houtwallen dé perceelgrenzen", "op Texel
bestaan de wallen uit gestapelde zoden", "op Goeree-Overflakkee liggen zandwallen rond de oude
akkers", "in de Krimpenerwaard horen geriefbosjes bij vrijwel elk erf". **Geen streektaal- of
dialectlemma's** (geen Friese spellingen e.d.); eigennamen van gebieden en documenten blijven
uiteraard gewoon staan. Dit is dé stap van "landelijk gemiddeld" naar "overal streekeigen".

### C. Soortverrijking in de dataset (nieuwe kolommen, nieuw verrijk-script)
Uit het rapport per soort beschikbaar (en elders verifieerbaar voor de rest van de inheemse set):
- `elementen`: in welke vormen toepasbaar (houtwal, singel, knotboom, griend, haag …) → vormen-
  kaartjes kunnen soorten dan dynamisch uit de dataset halen i.p.v. statische lijstjes
- `bloeitijd` (maanden) → facet "vroege bloeiers voor bijen (feb–apr)"
- `verdraagt`: knotten / afzetten / scheren / leivorm → facet "geschikt als knotboom"
- `eetbaar` + giftig-waarschuwing → facet "eetbaar landschap" (sluit aan op agroforestry-trend)
Bronnen: dit rapport (±40 srt), Ecopedia, Bomen en struiken van hier (Heg & Landschap), RCE.

### D. Stad-en-dorp-adviesblok (grootste gebruikerswinst)
Veel bezoekers klikken op hun eigen (stads)tuin en krijgen nu onze dunste fallback. Het rapport
levert de complete inhoud: 6 waarden van stadsgroen, 10 keuzecriteria (kroongrootte, boomspiegel,
allergie, ziektespreiding), 8 planttips (kabels/leidingen, afstand tot buren, bodemleven).
Bouwen als volwaardige adviessectie wanneer de locatie bebouwd is ("Niet indeelbaar"/antropogeen)
+ soortsuggesties kleine tuin uit de dataset (hoogte/kroon + TreeEbb-veld "verharding").

### E. Kleinere overnames
- **Hoogstamfruit**: plantafstanden als bandbreedte per soort (bronnen verschillen: LEU appel 10–15,
  kers 10–15, peer/pruim 8–10 vs. SLG appel ≥10, kers 12, peer/pruim 6) + boomkorf bij vee +
  verwijzing naar hoogstambrigades per regio + streekrassen-alinea.
- **Begrippenlijst** (afzetten, stobbe, autochtoon, drachtplant, gesteltak …): tooltips in de app +
  gidspagina (ook SEO-waarde).
- **Autochtoon ≠ alleen inheems**: alinea over autochtoon plantmateriaal (herkomst) in kennislaag,
  advies "vraag naar autochtone herkomst (Rassenlijst)" bij aanplant.
- **Bronnen toevoegen**: *Leestekens van het landschap* (Landschapsbeheer NL — landelijke
  elementen-encyclopedie, dé sleutel voor §3), *Behoud groen erfgoed* (RCE 2019), *Bomen en
  struiken van hier* (2014).
- Beheer-cycli uit het rapport (houtwal/kade/singel 10–15 jr, knot 4–8 jr, hakgriend 4–6 jr,
  struweelhaag 5–7 jr) vallen binnen onze reeds geverifieerde bandbreedtes → alleen vastleggen in
  docs/VERIFICATIE_maatregelen.md, geen tekstwijziging nodig.

## 3. Landelijke dekking: wat er echt nog mist

Belangrijk om scherp te hebben: **de kaartbasis is al landelijk** (PDOK/FGR/BRO/AHN/GMM/BKNSN
dekken heel Nederland; de 91 verhalen dekken alle FGR-regio's en alle 49 NSN-typen). De perceptie
"vooral Gelderland" komt door de bronnen van de maatregelen-catalogus (SLG, Landschap Overijssel,
Limburg). Wat per provincie ontbreekt zijn (1) element-varianten + streeknamen (§2A/B), (2) de
provinciale landschapstypologieën als verrijking van de verhalen, (3) de subsidie-ingangen.

### Per provincie: kernelement(en) die we missen + leidende documenten (te verifiëren bij uitvoering)
| Provincie | Ontbrekend/te verrijken | Leidende documenten |
|---|---|---|
| Groningen | wierden-erfbeplanting (iep!), maren-oevers, grasdijken | Kwaliteitsgids Groningen; Landschapsbeheer Groningen |
| Friesland | **elzensingels en houtwallen van de Friese Wouden**, veenpoelen | *Grutsk op 'e Romte* (prov. structuurvisie); beheerhandboeken Friese Wouden; LB Friesland |
| Drenthe | strubben (verhaal), esrand-singels, poelen in pingoruïnes | Kernkwaliteiten Drenthe; LB Drenthe |
| Overijssel | ✓ goed gedekt; streeknamen aanscherpen | **Catalogus Gebiedskenmerken** (verordening!); Landschap Overijssel |
| Flevoland | **erfsingel** (hét Flevolandse element), polderlanen | Landschapsvisie Flevoland; Het Flevolandschap |
| Gelderland | ✓ basis; streekgidsen benutten | SLG (al gebruikt); Gelderse streekgidsen |
| Utrecht | **houtkade/tiendweg/zuwe** (§2A) | **De Landschapswijzer (dit rapport)**; Kwaliteitsgids Utrechtse Landschappen |
| Noord-Holland | **zodenwallen op Texel**, strandwal-hagen | Leidraad Landschap & Cultuurhistorie; Landschap NH |
| Zuid-Holland | **zandwallen op Goeree-Overflakkee**, houtkaden, griendrestanten | Gebiedsprofielen ruimtelijke kwaliteit ZH |
| Zeeland | **welen/drinkputten**, heggen op kreekruggen, elzenmeten | LB Zeeland / Poldernatuur; Handboek Zeeuwse landschapselementen |
| Noord-Brabant | **Maasheggen/vlechtheggen**, bolle-akkerranden | Brabants Landschap (ErvenPlus); Maasheggen UNESCO-docs |
| Limburg | ✓ graft/holle weg gedekt; vlechtheg delen met NB | IKL; Landschapskader N- en M-Limburg |
| Landelijk | — | *Leestekens van het landschap*; Aanvalsplan Landschapselementen (10%-doel); RCE-kennisbank; BIJ12/ANLb (al in gebruik) |

### Subsidie: alléén doorverwijzen (afspraak 3 dec)
Geen subsidie-inhoud in de tool — regelingen veranderen per jaar en per provincie en claims daarover
zijn te riskant. Hooguit één neutrale verwijsregel: "Subsidie of hulp is soms mogelijk; kijk bij de
landschapsorganisatie van jouw provincie", met een link naar de startpagina van die organisatie
(geen regelingenpagina's, geen bedragen, geen voorwaarden).

## 4. Uitvoeringsplan (werkpakketten, elk met bronverificatie zoals in aug 2026)

| WP | Inhoud | Raakt |
|---|---|---|
| U0 | **Livegang** (bestaat al: docs/LIVEGANG.md — Rob doet fase 1–3, ±1 uur) | — |
| U1 | Catalogus-uitbreiding: 7 nieuwe vormen (§2A) + regiovarianten-as (§2B) + scoring/weging bijwerken + tests | content/maatregelen.yaml, services/advies.py, frontend "Wat kun jij doen" |
| U2 | Provincieronde: per provincie de leidende documenten verifiëren en NSN/FGR-verhalen verrijken met streeknamen en ontbrekende koppelingen (3 agents × 4 provincies) | content/context_descriptions.yaml, docs/VERIFICATIE_* |
| U3 | Soortverrijking: kolommen elementen/bloeitijd/verdraagt/eetbaar + verrijk-script + facetten in frontend en rapporten | data/, scripts/, static/ |
| U4 | Stad-en-dorp-adviesblok (§2D) | content/, services/advies.py, frontend |
| U5 | ~~Subsidiewegwijzer~~ **vervallen** — alleen een neutrale doorverwijsregel (zie §3), mee te nemen in U4 | — |
| U6 | Begrippenlijst + autochtoon-alinea + 3–4 nieuwe gidsartikelen (houtkade, poel aanleggen, eetbaar landschap, bomen in de stad) voor de bestaande publicatiepipeline | content/, site/ |

Volgorde: U1 → U2 ∥ U3 → U4 ∥ U5 → U6. Alles via Opus-agents met de vaste brondiscipline
(provinciale gidsen, LB-organisaties, RCE, WUR, Ecopedia — geen blogs), zoals vastgelegd in de
bestaande verificatie-workflow.

## 5. Bewust niet doen
Geen rassen-database hoogstamfruit (verwijzen naar LEU/pomologische verenigingen), geen
niet-groene erfgoed-elementen (terpen zelf, forten), geen poel-ontwerptool (wel het advies), geen
aparte provincie-apps — alles blijft één tool op één kaart.
