# Verificatie provincieronde Noord — Groningen, Friesland, Drenthe, Flevoland

Werkpakket U2, deel 1 van 3 (zie `docs/UITBREIDING_LANDELIJK.md` §3 en §4). Uitgevoerd op
3 december 2026.

**Brondiscipline.** Zelfde als `docs/VERIFICATIE_context.md`: alleen provincies,
Rijksoverheid (RCE, Rijkswaterstaat) en eerder gebruikte instituutsbronnen. Geen blogs,
geen commerciële of toeristische sites. Zoekresultaten van gemeentelijke
bestemmingsplannen, scripties en omroepen zijn wel gezien maar **niet** als bron gebruikt.

**Wat is gewijzigd.** Alleen tekstvelden (`ontstaan`, `versterken`, `bron`) in
`content/context_descriptions.yaml`. Geen nieuwe entries, geen wijziging van `id`,
`match`, `match_exact`, `titel` of volgorde. Geen soortnamen toegevoegd die nog niet in
het bestand stonden (alleen "zwarte els" en "meidoorn", die al voorkwamen). Geen
dialectwoorden, geen subsidie-inhoud.

**Kaartcheck vooraf.** Met de eigen services (`nsn_from_point`, `fgr_from_point`) is op
14 punten gekeken welke kaartwaarden een bewoner in deze provincies krijgt. Dat bepaalde
welke entries verrijkt moesten worden:

| Plek | FGR | NSN |
|---|---|---|
| Emmeloord, Dronten, Swifterbant, Lelystad, Almere/Zeewolde | Zeekleigebied | Meerbodem |
| Middag-Humsterland | Zeekleigebied | Zeekleivlakte |
| Loppersum | Zeekleigebied | Kreekrug |
| Oldambt (Finsterwolde) | Hogere Zandgronden | Grondmorenerug |
| Friese Wouden (Burgum) | Hogere Zandgronden | Es |
| Beetsterzwaag | Hogere Zandgronden | Dekzandrug |
| Alde Feanen | Laagveengebied | Water |
| Rolde | Hogere Zandgronden | Grondmorene plateau, -vlakte |
| Anloo (Drentsche Aa) | Hogere Zandgronden | Grondmorenerug |

Belangrijkste les: **heel Flevoland valt in FGR onder `zeekleigebied` en in de NSN onder
`meerbodem` (code Dr1)**. Het meerbodem-verhaal ging alleen over veenmeren uit de
zeventiende eeuw en klopte daardoor niet voor een Flevolander.

---

## Groningen

### Geraadpleegde documenten

| Titel | URL |
|---|---|
| Provincie Groningen, *Omgevingsvisie 'Dit wordt Groningen' 2026-2050* (mei 2026), §"Onze zeven deelgebieden uit de kwaliteitsgids" en de zeven kernkwaliteiten | https://www.provinciegroningen.nl/fileadmin/Omgevingsvisie_2026-2050_DEF_Online.pdf |
| Provincie Groningen / Stuurgroep Noord, *Nota Agrarische bouwblokken en landschap — Pilot regio Noord* (ca. 2005), hoofdstukken Waddenkust en Wierdenlandschap, erfinrichting | https://www.provinciegroningen.nl/fileadmin/user_upload/Documenten/Beleid_en_documenten/Documentenzoeker/Landbouw__veeteelt_en_visserij/Landbouw/Nota-Agrarische-bouwblokken-en-landschap.pdf |
| Dataset *Kwaliteitsgids landschappen – deelgebieden* (bevestigt de zeven deelgebieden) | https://data.overheid.nl/en/dataset/77296-kwaliteitsgids-landschappen---deelgebieden |

De **Kwaliteitsgids zelf** is niet als los document gevonden. De Omgevingsvisie 2026-2050
neemt de zeven deelgebieden en de kernkwaliteiten er wel uitgebreid uit over; die tekst is
gebruikt.

### Wat klopte

- `zeekleigebied`, `zeekleivlakte`, `kreekrug`, `terp`: het algemene verhaal (open
  kleilandschap, kreekruggen hoger door inklinking van de klei, terpen/wierden als
  woonheuvels) klopt en sluit aan op de deelgebiedsbeschrijving.
- `ontgonnen_hoogveen` / `ontgonnen_veenvlakte`: rechte kanalen en wijken, lintbebouwing,
  grote openheid; bevestigd voor de Veenkoloniën.

### Verrijkt

| Entry | Wat |
|---|---|
| `fgr/zeekleigebied` | Zin over wierden en terpen met slingerende natuurlijke waterlopen in Noord-Groningen en Noord-Friesland, en boerderijen in rijen langs oude dijken als groene eilanden |
| `nsn/zeekleivlakte` | Waddenkust-erf: gracht met een rij ruim geplante bomen rondom, waardoor de gebouwen zichtbaar blijven (Nota Agrarische bouwblokken). Advies aangevuld met deze open bomenrij als alternatief voor de dichte singel |
| `nsn/terp` | Terpen en wierden vooral in het kleigebied van Friesland en Groningen; dorpswierden én boerderijwierden; onregelmatige verkaveling met waterlopen. **Nieuw advies:** beplanting op een boerderijwierde los houden (solitaire boom, enkele meidoorn op de rand), niet dichtzetten. Het bestaande bomenkrans-advies is behouden maar beperkt tot de dorpsterp |
| `nsn/kreekrug` | Reeksen boerderijen op zulke ruggen of op kleine eigen woonheuvels (Centrale Woldgebied) |
| `nsn/grondmorenerug` | Oldambt: dorpen als groene linten met bomenrijen op de hogere ruggen, open polders eromheen |
| `nsn/pingoruine` | Provincie Groningen rekent pingoruïnes tot waardevol aardkundig reliëf (Westerkwartier, Gorecht) |
| `fgr/hogere_zandgronden`, `nsn/dekzandrug` | Zuidelijk Westerkwartier: lange smalle kavels met houtsingels, coulisselandschap |
| `nsn/ontgonnen_hoogveen`, `gmm/ontgonnen_veenvlakte` | Contrast tussen het lint met bomen langs weg en vaart en het open land erachter |
| `nsn/es`, `gmm/esdek_oud_bouwland` | Westerwolde genoemd bij het esdorpenlandschap |

### Aanbevelingen voor andere bestanden (niet zelf doorgevoerd)

- **`maatregelen.yaml`, vorm erfsingel / erfbeplanting:** een Groningen-variant verdient
  een zin: langs de waddenkust een *open* rij bomen rondom het erf, vaak met een gracht,
  die het erf omlijst in plaats van verbergt (Nota Agrarische bouwblokken). Op
  boerderijwierden juist losse beplanting en een solitaire boom.
- **`maatregelen.yaml`, solitaire boom / bomenrij:** wierden-context toevoegen: het zicht
  op het reliëf van de wierde mag niet worden dichtgezet.
- **Wegbeplanting/bomenrij langs linten** (Oldambt, Duurswold, Veenkoloniën) is in drie
  deelgebieden een kernkwaliteit; als die vorm in de catalogus staat, verdient hij een
  noordelijke zin.

### Niet kunnen verifiëren

- **Iep als typische wierden-erfboom** (genoemd in §3 van het plan): in geen enkele
  geraadpleegde provinciale of RCE-bron gevonden. De Nota noemt voor de waddenkust els, es
  en populier. Daarom is er **geen iep-claim** toegevoegd. De bestaande soortlijst van
  `zeekleigebied` en `zeekleivlakte` (met fladderiep en gladde iep) is ongemoeid gelaten.
- **Grasdijken** (plan §3): niet in de bronnen gevonden als beplantingsthema; niet verwerkt.
- **Maren** worden in de Omgevingsvisie letterlijk zo genoemd. Het woord is in de
  yaml-teksten bewust omschreven als "slingerende natuurlijke waterlopen", omdat het een
  streekwoord is (afspraak ABN). Wil de opdrachtgever het als eigennaam-achtige term
  toestaan, dan kan het er tussen haakjes bij.
- **Landschapsbeheer Groningen**: alleen via zoekresultaten gezien (erfbeplantingsprojecten),
  geen inhoudelijk document gelezen.

---

## Friesland

### Geraadpleegde documenten

| Titel | URL |
|---|---|
| Provincie Fryslân, *Omgevingsprogramma Erf-Goed 2025-2028* (CVDR729098) | https://lokaleregelgeving.overheid.nl/CVDR729098/ |
| RCE, *Elzensingels (cultuurhistorisch beheer)*, kennisbank | https://kennis.cultureelerfgoed.nl/index.php/Elzensingels_(cultuurhistorisch_beheer) |

*Grutsk op 'e Romte* (thematische structuurvisie, 2014; volgens een begrippenlijst bij een
vergunning in 2025 geactualiseerd) is **niet als leesbaar document bereikt**: de kopie op
commissiemer.nl gaf een 404 en een officiële PDF op fryslan.frl is niet gevonden. Het
Omgevingsprogramma Erf-Goed verwijst er wel naar als basis en noemt de drie bijzondere
historische cultuurlandschappen; dat is gebruikt.

### Wat klopte

- `laagveengebied` / `laagveenvlakte`: elzensingels als klassieke lijn langs kavelsloten
  is in lijn met RCE (elzensingels ook op de overgang van veen naar zand).
- `pingoruine`: Friesland staat al terecht in het verspreidingsrijtje.
- `terp`: klopt; terpen noemt de provincie een "uniek bezit".

### Verrijkt

| Entry | Wat |
|---|---|
| `fgr/hogere_zandgronden` | Friese Wouden: lange smalle kavels met houtwallen en elzensingels; advies houtwal aangevuld met "op nattere grond langs een sloot past een elzensingel beter" |
| `nsn/dekzandrug` | Friese Wouden: coulisselandschap van houtwallen en elzensingels rond lange smalle kavels |
| `nsn/dekzandvlakte` | RCE: elzensingels (rijen zwarte els langs sloot of greppel) staan vooral op natte, laaggelegen zandgrond en op overgangen van veen of klei naar zand; de meeste in de Noordelijke Friese Wouden. Advies: elzensingel als hakhout beheren, afzetten eens in de hooguit vijfentwintig jaar (RCE noemt een cyclus tot 25 jaar, afhankelijk van de groei) |
| `fgr/laagveengebied` | Provincie noemt het veenweidelandschap, naast kleiterpen- en houtwallenlandschap, een bijzonder historisch cultuurlandschap |
| `fgr/zeekleigebied`, `nsn/terp` | Friesland bij de terpen genoemd |

### Aanbevelingen voor andere bestanden (niet zelf doorgevoerd)

- **`maatregelen.yaml`, vorm houtwal en vorm elzensingel:** het onderscheid uit de
  RCE-kennisbank expliciet maken: de houtwal staat op een opgeworpen wal (hogere grond),
  de elzensingel staat zonder wal op de sloot- of perceelsgrens (natte grond); op de
  overgang nat-droog lopen ze in elkaar over. Friese Wouden als voorbeeldgebied noemen
  (ca. 3000 km elzensingels volgens RCE).
- **Beheertekst elzensingel:** hakhoutcyclus tot ca. 25 jaar, met tussentijds alleen
  overhangende takken verwijderen (RCE). Controleren of `maatregelen.yaml` hiermee
  strookt.

### Niet kunnen verifiëren

- **Grutsk op 'e Romte** zelf (zie boven): de landschapstypenkaart en de per-gebied
  beschrijvingen zijn niet gelezen.
- **Veenpoelen / dobben**: geen provinciale of RCE-bron gevonden die dobben in Friesland
  beschrijft (alleen een gemeentelijk document en een zoekfragment dat "dobbe" een
  verzamelterm voor ronde laagtes noemt). Niet verwerkt. Bovendien is "dobbe" een
  streekwoord.
- **Landschapsbeheer Friesland** en de beheerhandboeken Friese Wouden: niet gevonden als
  leesbaar document.
- Het Friese woord voor houtwal is bewust niet gebruikt (afspraak ABN).

---

## Drenthe

### Geraadpleegde documenten

| Titel | URL |
|---|---|
| Provincie Drenthe, *Omgevingsvisie Drenthe 2022* (vastgesteld door PS op 28 september 2022), §4.2.1 Landschapstypen en gebiedsbeschrijvingen | https://www.provincie.drenthe.nl/publish/pages/121516/w2204260-rew-omgevingsvisie_drenthe_2022-web.pdf |

"Kernkwaliteiten Drenthe" is geen apart document maar het kernkwaliteitenbeleid in deze
Omgevingsvisie (zes kernkwaliteiten: landschap, natuur, cultuurhistorie, archeologie,
aardkundig erfgoed, rust; met zes landschapstypen).

### Wat klopte

- `grondmorene_plateau`: Drents Plateau als voorbeeld klopt.
- `es` / `esdek_oud_bouwland`: open es met beplante rand; de provincie formuleert precies
  dit als beleid ("behoud van de open ruimte en het versterken van esrandbeplanting").
- `beekdal_*`: hooilanden in het beekdal, later verkaveld met houtwallen; klopt.

### Verrijkt

| Entry | Wat |
|---|---|
| `nsn/grondmorene_plateau` | Esdorpenlandschap op het Drents Plateau: brinken met eiken, open essen met bosjes langs de rand, beekdalen later kleinschalig door houtwallen, daarbuiten de vroegere heide. Nieuw advies: esrand- en beekdalrandbeplanting versterken, es en brede beekdalen open houden |
| `nsn/grondmorenerug` | Esdorpen op de overgang van hogere grond naar het natte beekdal |
| `nsn/es`, `gmm/esdek_oud_bouwland` | Essen in Drenthe omzoomd door bosjes, houtwallen of soms een ringwal; provinciaal beleid: open es behouden, esrandbeplanting versterken (alleen in `nsn/es`) |
| `fgr/hogere_zandgronden` | Esdorpen, open essen, bosjes langs de esrand, beekdalen met houtwallen |
| `nsn/laagveenvlakte` | Wegdorpenlandschap van de laagveenontginning: lintdorpen met bomen langs de weg, smalle kavels haaks op de weg, plaatselijk kavelgrensbeplanting |
| `nsn/ontgonnen_hoogveen`, `gmm/ontgonnen_veenvlakte` | Drentse Veenkoloniën bij het lint-contrast genoemd (opgaande bomen langs de wegen) |

### Aanbevelingen voor andere bestanden (niet zelf doorgevoerd)

- **`maatregelen.yaml`:** een vorm of variant "esrandbeplanting" (bosjes en houtwal langs
  de rand van de es) is in Drenthe letterlijk provinciaal belang. Als de catalogus een
  houtwal-vorm heeft, verdient die een Drentse zin over de esrand en de beekdalrand.
- **Brinkbomen (eiken op de brink)** zijn kenmerkend voor het esdorp; past mogelijk bij
  het geplande stad-en-dorp-adviesblok (U4).

### Niet kunnen verifiëren

- **Strubben**: de Omgevingsvisie noemt ze één keer ("essen, omzoomd door bosjes, strubben
  of soms een ringwal"), maar zonder uitleg. Het woord is een streekwoord en is daarom niet
  in de yaml gebruikt; de zin is verwerkt als "bosjes". Een verhaal over strubben (oude
  eikenbosjes) vraagt een eigen bron, bijvoorbeeld RCE of Staatsbosbeheer.
- **Poelen in pingoruïnes**: de Drentse Omgevingsvisie noemt pingoruïnes niet. Het
  bestaande `pingoruine`-verhaal (Geologie van Nederland) blijft staan; geen Drentse
  toevoeging.
- **Landschapsbeheer Drenthe**: niet geraadpleegd.

---

## Flevoland

### Geraadpleegde documenten

| Titel | URL |
|---|---|
| Rijkswaterstaat, *100 jaar Zuiderzeewet* (jaartallen droogvallen polders) | https://www.rijkswaterstaat.nl/water/waterbeheer/bescherming-tegen-het-water/100-jaar-zuiderzeewet |
| RCE, *Flevoland – Noordoostpolder, Toonbeeld van de wederopbouw* (gebiedsdocument, Visie Erfgoed en Ruimte) | https://www.cultureelerfgoed.nl/site/binaries/site-content/collections/documents/2016/01/01/flevoland-noordoostpolder-een-toonbeeld-van-wederopbouw/24_noordoostpolder_flevoland.pdf |
| Provincie Flevoland, Programma Landschap (ruimtelijkeplannen NL.IMRO.9924.ProgrLandschapFlev-VA01), p. 141 "Thema 5: rijke en robuuste groenstructuren" | https://ruimtelijkeplannen.nl/documents/NL.IMRO.9924.ProgrLandschapFlev-VA01/b_NL.IMRO.9924.ProgrLandschapFlev-VA01_141.pdf |

De **Landschapsvisie Flevoland** en het **Handboek Kernkwaliteiten Landschapsvisie
Flevoland** zijn gevonden
(https://www.flevoland.nl/getmedia/4ee2ec67-1227-4dbb-ab12-fe2a77699dd0/Landschapsvisie-Flevoland-dv.pdf,
https://www.flevoland.nl/getmedia/25a781a8-d610-4eba-b4f7-544177db0f0e/Handboek-Kernkwaliteiten-Landschapsvisie-Flevoland-dv.pdf)
maar waren te groot (> 10 MB) om op te halen. De losse pagina uit het Programma Landschap
bevat de kernpunten over beplanting.

### Wat klopte niet

- **`nsn/meerbodem` en `gmm/droogmakerij`** vertelden alleen het verhaal van veenmeren die
  vanaf de zeventiende eeuw met molens zijn drooggemalen, herkenbaar aan ringdijk en
  ringvaart. Flevoland krijgt op de kaart wél `meerbodem`, maar is in de twintigste eeuw uit
  de Zuiderzee drooggepompt. Opgelost door "Droogmakerijen zijn herkenbaar aan …" te
  nuanceren tot "De oudere droogmakerijen …" en een Flevoland-alinea toe te voegen.
- **`fgr/zeekleigebied`** zei alleen "vanaf de middeleeuwen bedijkt"; ook dat dekt
  Flevoland niet.

### Verrijkt

| Entry | Wat |
|---|---|
| `nsn/meerbodem` | Flevolandse polders als drooggepompte Zuiderzeebodem; Noordoostpolder 1942, Oostelijk Flevoland 1957, Zuidelijk Flevoland 1968 (Rijkswaterstaat); ingericht volgens plan met lanen, singels, bossen en erven als groene eilanden. Advies: in de Noordoostpolder is het erf aan drie zijden omzoomd door een erfsingel en aan de wegkant open (RCE); nieuw advies om aan te sluiten bij de lanen en singels van de polderopzet, die "het grote, open land een menselijke maat" geven (provincie) |
| `gmm/droogmakerij` | Zelfde Flevoland-alinea en erfsingel-advies |
| `fgr/zeekleigebied` | Flevolandse polders vallen onder zeekleigebied, maar zijn pas in de twintigste eeuw drooggemalen |

### Aanbevelingen voor andere bestanden (niet zelf doorgevoerd)

- **`maatregelen.yaml`, vorm erfsingel:** dé Flevolandse vorm. Voorstel voor een zin: in
  de Noordoostpolder omzoomt de erfsingel het erf aan drie zijden en blijft de wegkant open;
  in heel Flevoland liggen de erven als groene eilanden in de open polder (RCE; provincie
  Flevoland). Controleer daarnaast of `past_bij` van de erfsingel `meerbodem` en
  `droogmakerij` bevat, want daar landt een Flevolander op.
- **`maatregelen.yaml`, laan/bomenrij:** per polder een dragende hoofdstructuur:
  poldercarré met de Vogelweg (Zuidelijk Flevoland), polderparkwegen (Oostelijk Flevoland),
  dorpenring en assenkruis (Noordoostpolder). Geschikt als Flevoland-zin bij de laanvorm.
- **`content/README.md`**: de opmerking dat `meerbodem` ook de IJsselmeerpolders dekt, is
  nuttig voor toekomstige beheerders van de matchtabel.

### Niet kunnen verifiëren

- **Maatvoering en soortkeuze van erfsingels** (een zoekfragment noemde 5–7 m breed en
  vijf rijen plantgoed): alleen gezien in gemeentelijke bestemmingsplanbijlagen, niet in een
  provinciaal of RCE-document. Niet verwerkt.
- **Het Flevolandschap / Landschapsbeheer Flevoland**: niet als inhoudelijk document
  gelezen.
- Bodemverschillen tussen de polders (zandiger delen in de Noordoostpolder, kalkrijke jonge
  klei in Flevoland): niet uit een bron gehaald, dus niet toegevoegd.

---

## Landelijk

- **Leestekens van het landschap** is niet geraadpleegd (niet gevonden als vrij leesbaar
  document binnen deze ronde).

## Validatie

- YAML parseert; 91 entries, alle zeven verplichte velden gevuld.
- Structuurvelden (`id`, `match`, `match_exact`, `titel`, volgorde) ongewijzigd.
- Testsuite: `.venv\Scripts\python.exe -m pytest tests -q` → **320 passed**.
- Bijvangst: bij de puntsteekproef meldde `plantwijs/services/nsn.py` een fout bij het
  bouwen van de NSN-index (`'charmap' codec can't encode character '→'`). Dat is een
  Windows-consolecodering in een printregel, buiten deze opdracht; de lookup werkte daarna
  wel. Melden aan wie `services/` beheert.
