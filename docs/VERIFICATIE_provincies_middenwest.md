# Verificatie provincieronde Midden-West: Overijssel, Gelderland, Utrecht, Noord-Holland

Werkpakket U2, deel 2 van 3 (zie `docs/UITBREIDING_LANDELIJK.md` §3 en §4). Uitgevoerd op
3 december 2026. Opzet en werkwijze zoals in `docs/VERIFICATIE_provincies_noord.md`.

**Brondiscipline.** Alleen provincies (verordening, omgevingsvisie, kwaliteitsgids,
leidraad), een waterschap (HDSR), Landschap Erfgoed Utrecht (landschapsorganisatie) en de
eigen kaartservices. Geen blogs of toeristische sites. Zoekresultaten van texel.net,
gemeentelijke bestemmingsplannen, adviesbureau-rapporten voor initiatiefnemers en WUR-
rapporten die niet zijn geopend, zijn wel gezien maar **niet** als bron gebruikt.

**Wat is gewijzigd.** Alleen tekstvelden (`ontstaan`, `versterken`, `bron`) in
`content/context_descriptions.yaml`. Geen nieuwe entries, geen wijziging van `id`,
`match`, `match_exact`, `titel` of volgorde. Bij entries met al zes adviezen is een
bestaand advies aangevuld in plaats van een zevende toegevoegd; alleen `gmm/stuwwal` en
`nsn/stuwwal` (vijf adviezen) kregen een zesde. Geen nieuwe soortnamen: alleen namen die al
in het bestand stonden (zwarte els, schietwilg, meidoorn, haagbeuk, veldesdoorn). Geen
dialectwoorden, geen subsidie-inhoud.

**Kaartcheck vooraf.** Met de eigen services (`pdok.fgr_from_point`, `nsn.nsn_from_point`,
`pdok.gmm_from_wms`) is op 64 punten gekeken welke kaartwaarden een bewoner krijgt. Een
selectie:

| Plek | FGR | NSN | GMM |
|---|---|---|---|
| Raalte, Ootmarsum (essen) | Hogere zandgronden | Es | Dekzandvlakte / Droogdal |
| Delden, Hellendoorn, Lochem | Hogere zandgronden | Dekzandrug | – |
| Staphorst | Hogere zandgronden | Dekzandvlakte | Vlakte van ten dele verspoelde dekzanden |
| Rouveen, Mastenbroek | Hogere zandgr. / Laagveengebied | Laagveenvlakte | **Ontgonnen veenvlakte** |
| Twente bij Ootmarsum, Ede, Groesbeek, Zeist | Hogere zandgronden | Stuwwal / Stuifzandduin | Stuwwal / Landduinen |
| Beekbergen, Rheden (Veluwezoom) | Hogere zandgronden | Es | Stuwwal |
| Winterswijk | Hogere zandgronden | **Rivierterras zand** | – |
| Vorden, Gelderse Vallei | Hogere zandgronden | Beekdal zand/leem | Beekdalbodem / Dalvormige laagte |
| Buren, Tiel, Kesteren, Ooijpolder | Rivierengebied | Rivierkom / Stroomrug, oeverwal | Stroomrug / Rivierkomvlakte |
| Langbroek | Rivierengebied | Rivierkom | Stroomrugglooiing |
| Lopik, Benschop | Rivierengebied | Rivierkom / Stroomrug | Rivierkomvlakte |
| Kockengen, Kamerik | Laagveengebied / Rivierengebied | Laagveenvlakte | **Ontgonnen veenvlakte** |
| Leersum, Doorn (Heuvelrugflank) | Hogere zandgronden | Dekzandrug / Dekzandvlakte | Landduinen / gordeldekzandwelvingen |
| Texel, Hoge Berg | **Duinen** / Hogere zandgronden | Kreekbedding / **Es** | Getij-kreekbedding / dekzandvlakte |
| Texel, Den Burg | Hogere zandgronden | Dekzandvlakte | – |
| Beemster, Schermer, Waterland | Zeekleigebied | Meerbodem | Vlakte van meerbodemafzettingen |
| Wognum, Opperdoes (West-Friesland) | Zeekleigebied | Kreekrug | Getij-inversierug |
| Hem (West-Friesland) | Zeekleigebied | Zeekleivlakte | – |
| Limmen, Heiloo | Duinen / Niet indeelbaar | Strandwal | – |
| Egmond-Binnen | Duinen | Strandvlakte | – |

Belangrijkste lessen:

1. **GMM `Ontgonnen veenvlakte` staat ook op het laagveen** van de Kop van Overijssel en
   West-Utrecht (Rouveen, Mastenbroek, Kockengen, Kamerik). Het verhaal van
   `gmm/ontgonnen_veenvlakte` ging alleen over hoogveen dat voor turf is afgegraven
   (Veenkoloniën) en klopte daar niet. Opgelost met een alinea over de laagveenontginning.
2. **Texel landt op wisselende waarden**: FGR `Duinen` of `Hogere zandgronden`, NSN `Es`,
   `Kreekbedding`, `Dekzandvlakte` of `Strandvlakte`. De Texel-zin (wallen van graszoden) is
   daarom op meerdere plekken gezet.
3. **De Langbroekerwetering valt in NSN onder `Rivierkom`**, niet onder laagveen.

---

## Overijssel

### Geraadpleegde documenten

| Titel | URL |
|---|---|
| Provincie Overijssel, *Catalogus Gebiedskenmerken*, digitoegankelijke versie (colofon: ontwerp 22 april 2025), §1.1–1.5 natuurlijke laag, §2.1–2.11 laag van het agrarisch cultuurlandschap | https://www.overijssel.nl/media/l00bc0ku/catalogus-gebiedskenmerken-digitoegankelijke-versie.pdf |
| Provinciaal Blad, besluit Actualisatie 2026 Omgevingsverordening incl. Catalogus (gewijzigd vastgesteld t.o.v. ontwerp) | https://zoek.officielebekendmakingen.nl/prb-2026-10899.pdf (alleen via zoekresultaat gezien) |

De **vastgestelde versie** (https://www.overijssel.nl/media/mc5fqwjy/catalogus-gebiedskenmerken.pdf)
was te groot (> 10 MB). Gebruikt is de digitoegankelijke ontwerptekst van april 2025. Volgens
het Provinciaal Blad is de catalogus in 2026 *gewijzigd* vastgesteld; de verwerkte passages
(landschapstypen, kenmerken, ambities) zijn algemeen van aard, maar een controle tegen de
vastgestelde tekst is aan te raden.

### Wat klopte

- `es` / `esdek_oud_bouwland`: open es met beplante rand klopt; de provincie formuleert
  ook "de rand van de es als groene 'mantel'" en een beschermende regeling voor openheid en
  reliëf van de essen.
- `stuwwal`: de schuin opgestuwde lagen met afwisselend doorlatend en ondoorlatend
  materiaal worden letterlijk zo beschreven.
- `beekdal_*`: open dalbodem met beplante, hogere randen klopt.

### Verrijkt

| Entry | Wat |
|---|---|
| `fgr/hogere_zandgronden` | Salland en Twente: essen, oude hoeven met erf op de flank, beken en lanen |
| `nsn/es`, `gmm/esdek_oud_bouwland` | Overijssel beschermt openheid en reliëf van de essen; esrand als groene mantel (ook in het advies) |
| `nsn/dekzandrug`, `gmm/dekzandrug` | Essen en oude hoeven op de ruggen, erven op de flank |
| `nsn/dekzandvlakte`, `gmm/dekzandvlakte` | Maten- en flierenlandschap: natte hooi- en weilanden, hakhout langs sloten haaks op de beek als perceelgrens |
| `nsn/beekdal_zand_leem`, `gmm/beekdalbodem` | Zelfde maten-en-flierenbeeld (open kamers tussen coulissen, broekbos op de natste plekken); advies aangevuld met hakhout haaks op de beek en met wat schaduw op de oever (provinciale ambitie: inheemse bomen in beekdalen, koeler water) |
| `nsn/stuwwal`, `gmm/stuwwal` | Twentse stuwwallen grotendeels klei en keileem, daardoor nat met veel bronnen. **Nieuw advies:** bij bosaanplant loofhout of gemengd loof/naald (provinciale inspiratie; loofbomen verdampen minder water) |
| `fgr/laagveengebied`, `nsn/laagveenvlakte`, `gmm/ontgonnen_veenvlakte` | Kop van Overijssel: boerderijen in linten; slagenlandschap van Staphorst en Rouveen met lange smalle kavels en houtsingels; Polder Mastenbroek met boerderijen op huisterpen en erfbeplanting |

### Aanbevelingen voor andere bestanden (niet zelf doorgevoerd)

- **`maatregelen.yaml`, vorm houtsingel/elzensingel:** Overijssel-zin over het
  slagenlandschap: "bij Staphorst en Rouveen staan houtsingels langs de lange smalle kavels
  vlak bij het lint". Controleer of `past_bij` `laagveenvlakte` bevat.
- **`maatregelen.yaml`, vorm houtwal:** Overijssel-zin "de rand van de es als groene mantel
  van houtwallen en erfbeplanting".
- **`maatregelen.yaml`, vorm erfbeplanting / erfsingel:** in Polder Mastenbroek staan de
  boerderijen op huisterpen en wil de provincie de erfbeplanting versterken.
- **Hakhout langs beeksloten** (maten en flieren) is een herkenbare Overijsselse vorm; als
  de catalogus een hakhout- of struweelsingel heeft, past daar een zin bij.

### Niet kunnen verifiëren

- **Landschap Overijssel**: geen inhoudelijk document geopend.
- **"Kampen" in Twente/Salland**: de catalogus spreekt van "essen/kampen" in het oude
  hoevenlandschap maar legt het begrip niet uit; daarom alleen "oude hoeven" gebruikt.
- **Reggedal**: de steekproef bij Hellendoorn gaf NSN `Water` en `Dekzandrug`; de catalogus
  noemt de Regge alleen als rivier met natuurcomplex. Geen aparte Reggezin toegevoegd.
- De streekwoorden "maten" en "flieren" komen alleen voor in de officiële typenaam
  "maten- en flierenlandschap", die als eigennaam van het provinciale landschapstype is
  aangehaald, met uitleg in gewone woorden.

---

## Gelderland

### Geraadpleegde documenten

| Titel | URL |
|---|---|
| Provincie Gelderland, *Kernkwaliteiten Gelderse Nationale Landschappen*, vastgesteld door PS op 9 juli 2014 (bijlage bij de Omgevingsverordening) | https://repository.officiele-overheidspublicaties.nl/externebijlagen/exb-2019-11144/currentItem |

Gebruikte delen: regiobeschrijvingen (Winterswijk en Graafschap, Randmeren, Veluwemassief,
IJsselvallei), Gelderse Poort (Ooijpolder en Rijnstrangen, Stuwwal Nijmegen/bekken
Groesbeek), Rivierengebied (Buren–Kerk-Avezaath, De Regulieren), Veluwe (oostflank,
sprengen) en de begrippenlijst.

**Gelderse streekgidsen / Omgevingsvisie Gaaf Gelderland** en **Stichting Landschapsbeheer
Gelderland** zijn in deze ronde niet als aparte bron geopend; de kernkwaliteiten 2014 zijn de
juridisch verankerde beschrijving. Of de kernkwaliteiten onder de huidige omgevingsvisie nog
ongewijzigd gelden, is niet nagegaan.

### Wat klopte

- `oeverwal_stroomrug` / `stroomrug_oeverwal`: dorpen en boomgaarden op de oeverwal;
  bevestigd (Buren, Linge).
- `rivierkom` / `komvlakte`: open kommen met grienden; bevestigd.
- `stuwwal`: droge, beboste hoge delen; bevestigd voor het Veluwemassief.

### Verrijkt

| Entry | Wat |
|---|---|
| `fgr/rivierengebied` | Betuwe en Linge: kleinschalige oeverwallen met boomgaarden (vaak hoogstam), open kommen met grienden, populierenbosjes en rechte wegen met populieren; Ooijpolder in contrast met de beboste stuwwal |
| `nsn/stroomrug_oeverwal`, `gmm/oeverwal_stroomrug` | Betuwe en Linge (boomgaarden, hoogstam); Ooijpolder: smalle oeverwallen met bouwland, grasland en boomgaard |
| `nsn/rivierkom`, `gmm/komvlakte` | Betuwse kommen: grienden, populierenbosjes, rechte wegen met populieren |
| `nsn/stuwwal`, `gmm/stuwwal` | Sprengen aan de oostflank van de Veluwe en bij Nijmegen (Beek, Berg en Dal): gegraven bronnen die beken voedden voor watermolens, wasserijen en landgoederen |
| `nsn/es`, `gmm/esdek_oud_bouwland` | Grote open essen rond Winterswijk en aan de Veluwe-oostflank bij Wissel, Emst en Tongeren |
| `fgr/hogere_zandgronden` | Winterswijk: kleinschalig coulisselandschap van bosjes, houtwallen, beken en open essen |
| `nsn/beekdal_zand_leem`, `gmm/beekdalbodem` | Winterswijk: beken door kleinschalig landschap van bosjes en houtwallen |
| `nsn/dekzandrug`, `gmm/dekzandrug` | Gelderse Vallei: houtwallen en kampen (via De Landschapswijzer, zie Utrecht) |

### Aanbevelingen voor andere bestanden (niet zelf doorgevoerd)

- **`maatregelen.yaml`, vorm griend en knotboom:** Betuwse kommen (De Regulieren) als
  voorbeeldgebied: grienden en populierenbosjes horen bij de open kom.
- **`maatregelen.yaml`, vorm laan/bomenrij:** "in de Betuwse kommen zijn veel rechte wegen
  met populieren beplant" en "aan de Veluwerand lopen lange lanen van landgoederen tot op de
  Veluwe" (eikenlanen worden bij de landgoederen genoemd).
- **`maatregelen.yaml`, vorm haag:** in de Ooijpolder ligt bij de Duitse grens een
  heggenlandschap dat aansluit bij de Duffelt; geschikt als Gelderse zin bij de haag.
- **Rabatten** (begrippenlijst: opgehoogde stroken voor hakhoutteelt in natte gebieden,
  rivierengebied en Achterhoek) zijn een mogelijke regiovariant bij hakhout/bosje.

### Niet kunnen verifiëren

- **Achterhoeks coulisselandschap buiten Winterswijk**: de kernkwaliteiten noemen de
  Graafschap juist "grootschaliger" (bos en weiland, kastelen en buitenplaatsen). Daarom is
  de coulisse-zin beperkt tot Winterswijk.
- **Winterswijk krijgt NSN `Rivierterras zand`.** Dat verhaal gaat over Maas- en
  Rijnterrassen en past slecht. De kernkwaliteiten noemen wel een "duidelijke terrasrand
  (westzijde)" bij Winterswijk, maar zonder uitleg van de ontstaanswijze. Niet aangepast:
  daarvoor is een geologische bron (TNO-GDN of WUR) nodig. Aanbevolen als vervolgpunt.
- **Ooijpolder-punten** gaven deels FGR `Niet indeelbaar` en NSN `Stuwwal` (te dicht bij
  Nijmegen geprikt); bij Persingen en Ooij wel `Rivierkom` en `Stroomrug, oeverwal`.
- Het woord "pollen" (terpen in de Ooijpolder) is een streekwoord en niet gebruikt.
- **Veluwezoom** zelf (Rheden) gaf NSN `Es`; de sprengen-zin staat bij `stuwwal`. Een
  bewoner op de Veluwezoom ziet die dus alleen als de GMM-laag `Stuwwal` geeft (bij
  Beekbergen wel het geval).

---

## Utrecht

### Geraadpleegde documenten

| Titel | URL |
|---|---|
| Landschap Erfgoed Utrecht, *De Landschapswijzer* (maart 2021), lokale volledige tekst; elementen houtkade, houtwal, houtsingel, geriefhoutbosje, griend, knip- en scheerheg, hoogstamfruit, laan | lokale kopie (scratchpad), zie `docs/UITBREIDING_LANDELIJK.md` |
| Provincie Utrecht, *Kwaliteitsgids Utrechtse Landschappen*, katern Rivierengebied, "Kernkwaliteiten in hoofdlijnen" | https://geo.provincie-utrecht.nl/publiek/Kwaliteitsgids/pdf/Kernkwaliteiten_Rivierengebied.pdf |
| Provincie Utrecht, *Kwaliteitsgids Utrechtse Landschappen*, katern Groene Hart, "Kernkwaliteiten in hoofdlijnen" | https://geo.provincie-utrecht.nl/publiek/Kwaliteitsgids/pdf/Kernkwaliteiten_Groene_Hart.pdf |
| Hoogheemraadschap De Stichtse Rijnlanden, *Duizend jaar waterbeheer in de Stichtse Rijnlanden* (§4.1 Vrije opstrek en cope-ontginningen, §4.3 Schalkwijk en Langbroek) | https://hdsr.nl/publish/library/18/cultuurhistorische_waarden_publ_light.pdf |

### Wat klopte

- `laagveengebied` / `laagveenvlakte`: lange smalle kavels, veel water, elzensingels;
  bevestigd. De Landschapswijzer noemt elzensingels en knotbomenrijen in het open
  veenweidelandschap "meestal maar één rij".
- `stuwwal`: Utrechtse Heuvelrug als voorbeeld klopt.

### Verrijkt

| Entry | Wat |
|---|---|
| `fgr/laagveengebied`, `nsn/laagveenvlakte` | West-Utrecht: veen vanaf de elfde eeuw in strakke blokken ontgonnen (cope-ontginningen, HDSR); **houtkaden** = lage kaden beplant met hakhout, daar ook tiendwegen genoemd (Landschapswijzer). **Advies aangevuld:** houtkade met hakhout van zwarte els, schietwilg en meidoorn, eens per 10–15 jaar gefaseerd afzetten |
| `gmm/ontgonnen_veenvlakte` | Correctie: deze kaartwaarde staat ook op het laagveen van West-Utrecht en de Kop van Overijssel; daar is het veen vaak niet afgegraven maar alleen ontwaterd. Advies aangevuld met houtsingels/houtkade langs de kavels |
| `nsn/rivierkom`, `gmm/komvlakte` | Langbroekerwetering: kom met moerasbos, rond 1125 ontgonnen vanuit de gegraven wetering; lange smalle kavels, weilanden, landgoedbossen en kastelen (HDSR; Kwaliteitsgids). Lopikerwaard: beplante dijken en kaden (Kwaliteitsgids Groene Hart). Advies: rond de Langbroekerwetering singels en bosjes langs de kavels (halfopen beeld), in de Lopikerwaard een houtkade |
| `nsn/stroomrug_oeverwal`, `gmm/oeverwal_stroomrug`, `fgr/rivierengebied` | Kromme Rijngebied: hoogstamboomgaarden en geschoren hagen als erfgrens. Advies aangevuld: geschoren haag van haagbeuk of veldesdoorn (soorten uit de Landschapswijzer) |
| `nsn/dekzandrug`, `gmm/dekzandrug` | Flanken van de Utrechtse Heuvelrug en Gelderse Vallei: houtwallen en kampen (Landschapswijzer; Kwaliteitsgids: "steilrand en een kampengebied op de flank") |
| `nsn/stuwwal`, `gmm/stuwwal` | Statige lanen op de Heuvelrug (Landschapswijzer) |

### Aanbevelingen voor andere bestanden (niet zelf doorgevoerd)

- **`maatregelen.yaml`, nieuwe vorm houtkade:** de Landschapswijzer levert definitie,
  soorten (zwarte els, es, lijsterbes, meidoorn, schietwilg), beheer (hakhout afzetten eens
  per 10–15 jaar, gefaseerd, eventueel met overstaanders) en gebied (Lopikerwaard en het
  westelijk veenweidegebied). Kenmerk tiendweg: aan beide zijden een watervoerende sloot.
  `past_bij` zou in elk geval `laagveenvlakte`, `laagveengebied`, `ontgonnen_veenvlakte` en
  `rivierkom` moeten bevatten: Lopik en Benschop landen in NSN op `rivierkom`. Let bij
  soortkeuze op essentaksterfte (gewone es staat in de Landschapswijzer-lijst).
- **`maatregelen.yaml`, vorm geriefhoutbosje:** in West-Utrecht vaak met een ringsloot
  tegen vee (Landschapswijzer); karakteristiek in Kromme Rijnstreek (Langbroekerwetering),
  Gelderse Vallei en Utrecht-West.
- **`maatregelen.yaml`, vorm griend:** Vijfheerenlanden en Kromme Rijnstreek, met
  essenhakhout in het Langbroekerweteringgebied (Landschapswijzer).
- **`maatregelen.yaml`, vorm haag:** knip- en scheerheg kenmerkend voor het Kromme
  Rijngebied als erfafscheiding (Landschapswijzer).
- **Zuwe**: de HDSR-bron legt uit dat zijkaden zijdwendes of zuwen heten (bijv. de Zuwedijk
  bij Schalkwijk). Het woord is streekeigen en daarom niet in de yaml gebruikt; als
  eigennaam (Zuwedijk) kan het in een gidsartikel (U6).

### Niet kunnen verifiëren

- **Kwaliteitsgids, katern Utrechtse Heuvelrug**: het bestand is niet gevonden onder de
  verwachte naam; alleen de katernen Rivierengebied en Groene Hart zijn gelezen. De
  Heuvelrug-zinnen steunen op de Landschapswijzer en het katern Rivierengebied.
- **Provinciaal themadocument Kromme Rijn / Langbroek** (TT2_Kromme Rijn_Langbroek.pdf) was
  te groot (> 10 MB).
- **Eemland** (steekproef: FGR `Zeekleigebied`, NSN `Laagveenvlakte`) is niet apart
  onderzocht; het Gelderse document noemt Arkemheen-Eemland als Nationaal Landschap.
- **Copeontginning als woord** is vermeden (vakterm); in de yaml staat "in strakke blokken
  ontgonnen".

---

## Noord-Holland

### Geraadpleegde documenten

| Titel | URL |
|---|---|
| Provincie Noord-Holland, *Bijzonder Provinciaal Landschap Texel – Oude Land en aandijkingen* (kernkwaliteiten, bijlage provinciale verordening, in lijn met de Leidraad) | https://www.ruimtelijkeplannen.nl/documents/NL.IMRO.9927.POVPNH-ON01/b_NL.IMRO.9927.POVPNH-ON01_962.pdf |
| Provincie Noord-Holland, *Leidraad Landschap en Cultuurhistorie*, ensemble Texel | https://leidraadlc.noord-holland.nl/ensembles/texel/ |
| Idem, ensemble West-Friesland Midden (pdf, 2018) | https://leidraadlc.noord-holland.nl/wp-content/uploads/2017/06/download-West-Friesland-Midden-PDF-180329.pdf |
| Idem, ensemble Schermer-Beemster | https://leidraadlc.noord-holland.nl/ensembles/schermer-beemster/ |
| Idem, ensemble Noord-Kennemerland | https://leidraadlc.noord-holland.nl/ensembles/noord-kennemerland/ |

De Leidraad-pdf van 2010 (https://www.noord-holland.nl/bestanden/pdf/Leidraad%20LenC%202010.pdf)
was te groot; de actuele Leidraad staat per ensemble online en die pagina's zijn gebruikt.

### Wat klopte

- `strandwal` / `strandvlakte`: dorpen en landgoederen op de wallen, natte en open
  vlaktes ertussen; bevestigd voor Noord-Kennemerland.
- `meerbodem` / `droogmakerij`: ringdijk, ringvaart en strakke rechthoekige verkaveling;
  bevestigd voor Beemster en Schermer.
- `kreekrug`: inversie (zandige geulvulling klinkt minder in dan klei) wordt in het ensemble
  West-Friesland Midden letterlijk zo uitgelegd.

### Verrijkt

| Entry | Wat |
|---|---|
| `fgr/hogere_zandgronden`, `fgr/duinen`, `nsn/dekzandvlakte`, `nsn/es` | **Texel:** op het Oude Land rond de Hoge Berg (keileembult) scheiden op de hogere grond geen houtwallen maar **wallen van gestapelde graszoden** de percelen; op de lagere grond zijn sloten de kavelgrens. In ABN beschreven, het Texelse woord is niet gebruikt |
| `nsn/kreekbedding` | Texel: wadkreken in de polders rond het Oude Land; rietlanden en bosschages bij de kreken, polders zelf open |
| `nsn/kreekrug` | West-Friesland: twee hoofdtakken kreekruggen (Hoogwoud–Medemblik, Hoogwoud–Enkhuizen); dorpen als lange, licht gebogen linten met stolpboerderijen; erfbeplanting en tuinen bepalen het groene beeld |
| `nsn/zeekleivlakte`, `fgr/zeekleigebied` | West-Friese linten met stolpen, erfbeplanting en tuinen; Beemster met lanen en beplante erven |
| `nsn/meerbodem`, `gmm/droogmakerij` | Beemster: lanen omlijsten de open polderkamers, erfbeplanting hoort bij het weelderige beeld; Schermer: rond het vierkante erf een sloot met een (dubbele) bomenrij. Advies aangevuld |
| `nsn/strandwal`, `gmm/strandwal_strandvlakte` | Noord-Kennemerland: drie strandwallen (Castricum, Limmen, Heiloo), landgoederen en buitenplaatsen uit de 17e–18e eeuw; duinzoom met hagen en singels. Advies: contrast besloten wal / open vlakte |
| `nsn/strandvlakte` | Open strandvlakten met zicht op de duinen; provincie wil die openheid behouden |

### Aanbevelingen voor andere bestanden (niet zelf doorgevoerd)

- **`maatregelen.yaml`, vorm houtwal (regiovariant Texel):** "Op Texel bestaan de wallen
  op de hogere grond van het Oude Land uit gestapelde graszoden; daar plant je geen
  houtwal maar herstel je de graswal." Dit is formeel geen houtige vorm; overweeg het als
  regiovariant-tekst of als gidsartikel.
- **`maatregelen.yaml`, nieuwe vorm poel:** Texelse kolken zijn volgens de provincie
  "gegraven ronde vergaarbekkens voor zowel regenwater als zoete kwel", drinkwater voor het
  vee. In ABN "drinkpoel"; het woord *kolk* hooguit als eigennaam/streeknaam tussen haakjes,
  conform de afspraak in `UITBREIDING_LANDELIJK.md` §2A.
- **`maatregelen.yaml`, erfbeplanting/bomenrij:** Schermer-erf met sloot en (dubbele)
  bomenrij; Beemster-ringdijk met bomen aan de polderzijde (Schermer-ringdijk juist
  onbeplant).
- **`maatregelen.yaml`, haag/singel:** duinzoom Noord-Kennemerland met hagen en singels;
  vraagt om "streekeigen erfbeplanting" bij nieuwbouw.

### Niet kunnen verifiëren

- **Geestgronden**: de Leidraad-pagina Noord-Kennemerland noemt "geesten" alleen als laag
  in het gelaagde landschap, zonder uitleg. Niet verwerkt.
- **Strandwal-hagen als soortkeuze** (plan §3): de Leidraad noemt hagen en singels, maar
  geen soorten. Geen soortclaim toegevoegd.
- **Waterland** (steekproef: NSN `Meerbodem`) en **Wieringen** (NSN `Es`, GMM `Stuwwal`)
  zijn niet apart onderzocht.
- **Landschap Noord-Holland**: niet geraadpleegd.
- **Zuid-Kennemerland en Noordzeekust**: niet geopend.

---

## Validatie

- YAML parseert; 91 entries, alle zeven verplichte velden gevuld; `versterken` per entry
  4–6 adviezen.
- Structuurvelden (`id`, `match`, `match_exact`, `titel`, volgorde) ongewijzigd.
- Soortnamen: geen nieuwe; alleen namen die al in het bestand stonden.
- Testsuite: `.venv\Scripts\python.exe -m pytest tests -q` → **326 passed** (de suite is
  sinds de opdracht met 6 tests gegroeid; niet door deze ronde).
- Bijvangst: `plantwijs.services` is alleen te importeren met `PYTHONPATH=.` vanuit de
  projectmap; de puntsteekproef werkte daarna zonder fouten (geen charmap-melding meer met
  `PYTHONIOENCODING=utf-8`).
