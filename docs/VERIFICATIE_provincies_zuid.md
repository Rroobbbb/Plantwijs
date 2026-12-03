# Verificatie provincieronde Zuid: Zuid-Holland, Zeeland, Noord-Brabant, Limburg

Werkpakket U2, deel 3 van 3 (zie `docs/UITBREIDING_LANDELIJK.md` §3 en §4). Uitgevoerd op
3 december 2026. Opzet en werkwijze zoals in `docs/VERIFICATIE_provincies_noord.md` en
`docs/VERIFICATIE_provincies_middenwest.md`. Inclusief de extra verificatietaak
(vlechtheg/Maasheggen, poel, invasieve-soortenlijst), zie het slot.

**Brondiscipline.** Provincies (kroonjuwelenoverzicht Zuid-Holland, uitvoeringsprogramma
Nationaal Landschap Zeeland, Zeeuwse Omgevingsvisie), RCE (Panorama Landschap), het
Kenniscentrum Immaterieel Erfgoed Nederland, de Nationale UNESCO Commissie, NVWA/Naturalis
(veldgids invasieve houtige planten), RAVON (poelen) en één gemeentelijke regeling (definities
zandwallen Goeree). Gezien maar **niet** als bron gebruikt: ANWB-routes, Omroep Brabant,
NOS, BNNVARA, Wikipedia, bestemmingsplanbijlagen, IVN-folders en een masterscriptie.

**Wat is gewijzigd.** Alleen tekstvelden (`ontstaan`, `versterken`, `bron`) in
`content/context_descriptions.yaml`. Geen nieuwe entries, geen wijziging van `id`,
`match`, `match_exact`, `titel` of volgorde. Waar een entry al zes adviezen had, is een
bestaand advies aangevuld; entries met vijf adviezen kregen er hooguit één bij
(`nsn/strandvlakte`, `nsn/kreekrug`, `nsn/restgeul`, `nsn/dekzandvlakte`,
`gmm/dekzandvlakte`). Soortnamen: alleen namen die al in het bestand stonden (eenstijlige
meidoorn, meidoorn, iep, eik, berk, populier, es). "Braam" uit de Goeree-bron is bewust
niet overgenomen, want *Rubus* staat niet in de dataset. Geen dialectwoorden: *schurveling*,
*haaimeet* en *weel* staan niet in de yaml; *Schurvelingenlandschap* staat alleen in het
bronveld, als eigennaam van het provinciale kroonjuweel. Geen subsidie-inhoud: de
gemeentelijke subsidieregeling van Goeree-Overflakkee is alleen gebruikt voor de
definities van de wallen, en het bronveld noemt alleen de toelichting.

---

## Kaartcheck vooraf

Met `pdok.fgr_from_point`, `nsn.nsn_from_point` en `pdok.gmm_from_wms` is op 64 punten
gekeken welke kaartwaarden een bewoner krijgt. Met `context.entry_id` is daarna
nagegaan welk verhaal op elke waarde landt. Een selectie:

| Plek | FGR | NSN | GMM (verhaal) |
|---|---|---|---|
| Ouddorp W/N (Goeree) | Duinen | Strandvlakte | afgraving van duinen of strandwallen / ingesloten strandvlakte (`strandwal_strandvlakte`) |
| Ouddorp-oost, Stellendam, Goedereede, Melissant | Zeekleigebied | Zeekleivlakte | Vlakte van getij-afzettingen (**onbekend**) |
| Berkenwoude, Lekkerkerk, Noordeloos | Laagveengebied | Laagveenvlakte | Ontgonnen veenvlakte |
| Kinderdijk | Zeekleigebied | Kreekbedding | Boezemland (**onbekend**) |
| Streefkerk, Hoeksche Waard, Rockanje | Zeekleigebied | Zeekleivlakte | Vlakte van getij-afzettingen (**onbekend**) |
| Dordtse Biesbosch | Zeekleigebied | Zoetwatergetijdenafzetting | kunstmatig reliëf (onbekend) |
| Wassenaar / Oegstgeest | Niet indeelbaar | Strandvlakte / Strandwal | – |
| Grijpskerke, Middelburg-zuid (Walcheren) | Zeekleigebied | Zeekleivlakte | (plaatselijk gemoerde) getij-afzettingen (**onbekend**) |
| Meliskerke, Nisse | Zeekleigebied | Kreekrug | Getij-inversierug (**onbekend**) |
| Kapelle, 's-Heer Arendskerke | Zeekleigebied | Kreekrug | – |
| Zierikzee-oost | Zeekleigebied | Kreekbedding | Getij-kreekbedding (**onbekend**) |
| Groede | Zeekleigebied | Kreekrug | Strandwal |
| Aardenburg | Hogere zandgronden | Kreekrug | Dekzandrug |
| Klundert (West-Brabant) | Zeekleigebied | Kreekrug | Getij-oeverwal (`oeverwal_stroomrug`, **rivierverhaal**) |
| Maasheggen bij Oeffelt, Beugen, Boxmeer | Rivierengebied | **Restgeul** (3×), Rivierterras zand, Water | Rivierdalbodem (`beekdalbodem`), Restgeul (onbekend) |
| Sambeek, Beugen, Boxmeer, Cuijk (dorpen) | Hogere zandgr. / Rivierengebied | **Rivierduin** | Terrasafzettingswelvingen, **Plateau-achtige storthoop** (`loss_glooiing_plateau`) |
| Vierlingsbeek | Hogere zandgronden | Rivierterras zand | Dalvlakteterras (`rivierterras`) |
| Sint-Oedenrode, Schijndel, Boxtel, Dongen, Zundert, Bergeijk | Hogere zandgronden | Dekzandvlakte | Dekzandvlakte |
| Liempde, Heesch, Uden, Deurne, Weert | Hogere zandgronden | **Es** | – |
| Oisterwijk | Hogere zandgronden | Beekdal zand/leem | – |
| Loonse en Drunense Duinen | Hogere zandgronden | Stuifzandduin | Landduinen |
| Maasduinen bij Well, Elsteren | Hogere zandgronden | Rivierduin | Landduinen / Dalvlakteterras |
| Bergen L., Hamert, Wanssum, Beesel, Haelen, Kessel, Venlo, Swalmen, Echt, Thorn | Rivierengebied / Hogere zandgr. / Niet indeelbaar | Rivierterras zand | Dalvlakteterras |
| Ohé en Laak | Rivierengebied | Restgeul | Restgeul |
| Venray, Horst, Nederweert | Hogere zandgronden | Dekzandvlakte | Complex van dekzandwelvingen |
| Baarle (51,44 N 4,93 O) | **Duinen** | geen waarde | – |

Belangrijkste lessen:

1. **Het Maasheggengebied landt in NSN vooral op `Restgeul`, `Rivierterras zand` en
   `Rivierduin`**, niet op `Uiterwaard` of `Rivierkom`. De Maasheggen-zinnen staan daarom
   bij die entries en bij `fgr/rivierengebied`. Dat heeft ook gevolgen voor de vorm
   vlechtheg (zie de extra verificatietaak).
2. **GMM `Rivierdalbodem` (Maasdal) landt op `beekdalbodem`**, een verhaal over een beek in
   het zandlandschap. Dat klopte niet en is tekstueel opgelost met een zin over de
   dalbodem van de Maas.
3. **GMM `Plateau-achtige storthoop` (bij Cuijk en Sambeek) landt op
   `loss_glooiing_plateau`**, het Zuid-Limburgse lössverhaal, via de deeltekst "plateau".
   Een bewoner in het Land van Cuijk las dus over graften en löss. Tekstueel opgevangen met
   een waarschuwingszin; de echte oplossing ligt in de match (zie aanbevelingen).
4. **Bijna alle GMM-waarden van het Zuidwestelijke zeekleigebied vallen op `onbekend`**:
   `Vlakte van getij-afzettingen`, `(Welvingen in / Vlakte van) plaatselijk gemoerde
   getij-afzettingen`, `Getij-kreekbedding`, `Getij-inversierug` en `Boezemland`. De
   huidige GMM-legenda schrijft "getij-" en niet "getijde-". De matchterm
   `"vlakte van getijde-"` bij `gmm/komvlakte` vangt daardoor niets, en hoorde daar
   inhoudelijk ook niet (een getijvlakte is geen rivierkom). `Getij-oeverwal` (Klundert)
   krijgt het rivierverhaal van `oeverwal_stroomrug`.
5. **NSN `Es` is in Brabant en Midden-Limburg wijdverbreid** (Liempde, Heesch, Uden,
   Deurne, Weert). Het es-verhaal ging alleen over het noorden en oosten; de Brabantse
   bolle akkers en de kampen in de Peel zijn toegevoegd.
6. **Baarle**: de FGR geeft hier `Duinen` en BKNSN niets (vermoedelijk een Belgische
   enclave). Niet verder onderzocht.

---

## Zuid-Holland

### Geraadpleegde documenten

| Titel | URL |
|---|---|
| Provincie Zuid-Holland, *Bijlage. Overzicht en beschrijving Zuid-Hollandse kroonjuwelen cultureel erfgoed* (bij het besluit tot vaststelling van de handreikingen, juni 2026) | https://www.zuid-holland.nl/publish/besluitenattachments/vaststelling-handreikingen-voor-beschermde-provinciale-kroonjuwelen-cultureel-er/bijlage-overzicht-kroonjuwelen-cultureel-erfgoed-zuid-holland.pdf |
| Gemeente Goeree-Overflakkee, *Subsidieregeling schurvelingen- en zandwallengebied* (2019), alleen artikel 1 (definities) en bijlage 2 (toelichting) | https://lokaleregelgeving.overheid.nl/CVDR623348/1 |

Gebruikte kroonjuwelen: 1 Landgoed Keukenhof, 5 Landgoederenzone Wassenaar/Den Haag,
8 Middengebied Krimpenerwaard, 9 Kerngebied Midden-Delfland, 10 Panorama Kinderdijk,
11 Zandwallen- en Schurvelingenlandschap Ouddorp en 12 Polder de Biesbosch.

**Niet opgehaald:** de *Gebiedsprofielen ruimtelijke kwaliteit* (Goeree-Overflakkee 2012,
Alblasserwaard-Vijfheerenlanden, profiel 7) en de *Handreiking kroonjuweel Zandwallen en
Schurvelingen* waren groter dan 10 MB, en de overzichtspagina van de gebiedsprofielen gaf
een 404. Het *Handboek groenblauw* (Alblasserwaard-Vijfheerenlanden) was ook te groot.

### Wat klopte

- `laagveengebied` / `laagveenvlakte`: open veenweide met knotwilgen en weinig opgaand
  groen klopt voor de Krimpenerwaard.
- `zoetwatergetijdenafzetting`: Biesbosch met grienden; de Dordtse Biesbosch landt
  inderdaad op dit label.
- `strandwal` / `strandvlakte`: landgoederen op de wallen en open, natte vlakten ertussen
  klopt ook voor de Zuid-Hollandse landgoederenzone.
- `rivierduin`: het donkverhaal (begraven onder veen en klei) past bij de Alblasserwaard.

### Verrijkt

| Entry | Wat |
|---|---|
| `fgr/duinen`, `nsn/strandvlakte`, `gmm/strandwal_strandvlakte` | **Kop van Goeree:** kleine middeleeuwse akkers in de binnenduinrand met een aarden wal van ongeveer een meter hoog en een greppel, beplant met stekelige struiken zoals meidoorn, als perceelgrens en veekering; later afgegraven akkers met zandwallen tot vier meter hoog, eerst begroeid met meidoorn en iep, later vooral eik. In ABN beschreven. Advies: beplanting op bestaande wallen versterken, wallen niet afgraven |
| `gmm/strandwal_strandvlakte` | Afgegraven strandwallen en duinen (zanderijen, Ouddorp) staan op de kaart ook onder deze landvorm |
| `nsn/strandwal`, `nsn/strandvlakte`, `gmm/strandwal_strandvlakte` | Oude strandwal Voorburg–Leidschendam–Voorschoten, jongere Den Haag–Wassenaar–Leiden; landgoederenzone; Veenzijdse Polder als weiland in de strandvlakte. Bij Lisse nog hakhoutpercelen en weilanden in de strandvlakte |
| `fgr/laagveengebied`, `nsn/laagveenvlakte`, `gmm/ontgonnen_veenvlakte` | **Krimpenerwaard:** ontginningsverkaveling en watersysteem nog grotendeels intact; erfbeplanting, rijen knotwilgen, eendenkooien en geriefbosjes maken het open veenweidelandschap beleefbaar. Advies aangevuld met erfbeplanting en een klein geriefbosje |
| `nsn/rivierduin`, `gmm/rivierduin_donk` | Schoonenburgsche Heuvel bij Kinderdijk, met 3,9 meter de hoogste donk van Zuid-Holland |
| `nsn/kreekrug` | Midden-Delfland: boerderijen op een kreekrug, hoger dan het ingeklonken veen |
| `nsn/zoetwatergetijdenafzetting` | Polder de Biesbosch (1926): open, planmatige polder met rijen populieren en essen langs wegen en dijken en restanten van getijdengeulen |

### Aanbevelingen voor andere bestanden (niet zelf doorgevoerd)

- **`maatregelen.yaml`, vorm houtwal of struweelhaag (regiovariant Goeree):** "Op de Kop van
  Goeree liggen rond kleine akkers lage aarden wallen met meidoorn uit de middeleeuwen en
  hogere zandwallen uit later tijd; herstel daar de beplanting op de bestaande wallen."
  `past_bij` zou `duinen` en `strandvlakte` moeten bevatten (Ouddorp landt daar).
- **`maatregelen.yaml`, geriefhoutbosje/boomgroep en knotboom:** Krimpenerwaard als
  voorbeeldgebied (geriefbosjes, eendenkooien, rijen knotwilgen). De uitspraak uit
  `UITBREIDING_LANDELIJK.md` §2B dat er "bij vrijwel elk erf" een geriefbosje hoort, is
  **niet** bevestigd; de provincie noemt ze alleen als beeldbepalend.
- **`maatregelen.yaml`, laan/bomenrij:** Polder de Biesbosch, rijen populieren en essen
  langs wegen en dijken (let bij es op essentaksterfte).
- **`maatregelen.yaml`, houtkade:** de vorm noemt Zuid-Holland en "zoals in de
  Lopikerwaard". Voor Zuid-Holland zelf (Krimpenerwaard, Alblasserwaard) is in deze ronde
  geen bron over houtkaden gevonden; de kroonjuwelentekst noemt ze niet.

### Niet kunnen verifiëren

- **Houtkaden en tiendwegen in Krimpenerwaard en Alblasserwaard**: geen provinciale tekst
  bereikbaar. Niet in de yaml gezet.
- **Griendrestanten aan de Biesboschrand**: niet apart onderzocht; de bestaande
  griendtekst bij `zoetwatergetijdenafzetting` (RCE, OBN) blijft staan.
- **Of Polder de Biesbosch zelf op NSN `Zoetwatergetijdenafzetting` landt**: niet
  geprikt; de zin is algemeen geformuleerd ("delen van de vroegere Biesbosch").
- **Alblasserwaard** buiten Kinderdijk: alleen een zoekfragment uit het gebiedsprofiel
  ("systematisch ontgonnen kamers begrensd door kades met linten"); niet verwerkt.

---

## Zeeland

### Geraadpleegde documenten

| Titel | URL |
|---|---|
| Provincie Zeeland, *Uitvoeringsprogramma Nationaal Landschap Zuidwest Zeeland. Van beleid naar uitvoering*, vastgesteld door GS op 11 juli 2006 (§2.3 kernkwaliteiten uit het Omgevingsplan; §3.2–3.4 Walcheren, Zak van Zuid-Beveland, West Zeeuws-Vlaanderen) | https://www.vliz.be/imisdocs/publications/ocrd/211456.pdf |
| Provincie Zeeland, *Zeeuwse Omgevingsvisie*, deel A §1.6 Zeeuwse kernkwaliteiten (ter controle) | https://lokaleregelgeving.overheid.nl/CVDR709100/2 |
| Provincie Zeeland, Nationaal Georegister: definitie weel (zoekfragment) | https://nationaalgeoregister.nl/geonetwork/srv/metadata/4e3cb425-f611-4932-9eee-d832b8006b1c |

Het uitvoeringsprogramma is van 2006, maar geeft de kernkwaliteiten uit het toenmalige
Omgevingsplan. De huidige Omgevingsvisie noemt in §1.6 dezelfde dragers ("kreekruggen,
poelgronden", "oude dijken", "boomgaarden", hofsteden tussen boomgroepen), dus de verwerkte
passages zijn niet achterhaald.

### Wat klopte

- `kreekrug`: kreekruggen als hogere ruggen met dorpen, boerderijen en wegen en open
  laagten ertussen; bevestigd voor Walcheren en Zuid-Beveland.
- `zeekleigebied` / `zeekleivlakte`: open polders met rechte kavels; bevestigd, met de
  kanttekening dat het Zeeuwse oudland kleinschaliger en onregelmatiger is.

### Verrijkt

| Entry | Wat |
|---|---|
| `fgr/zeekleigebied`, `nsn/zeekleivlakte` | Walcheren en Zak van Zuid-Beveland: dorpen en boerderijen op de kreekruggen, lage gronden ertussen open en gevoelig voor vernatting; veel beplante binnendijken, vaak met populieren en hier en daar struweel; bloemdijken op zonnige zuidhellingen. **Advies aangevuld:** nooit op of langs een dijk planten zonder overleg met het waterschap |
| `nsn/kreekrug` | Walcheren: kreekruggen in een rasterpatroon, beplanting maakt ze kleinschalig. **Nisse (Zak van Zuid-Beveland):** heggenlandschap met heggen op de kavelgrenzen, oude drinkpoelen voor het vee en een hobbelig maaiveld door vroegere veenwinning. Nieuw advies: heg op de kavelgrens, oude drinkpoel open en zonnig houden |
| `gmm/dekzandrug` | Ten zuiden van Aardenburg: besloten, kleinschalig landschap op evenwijdige dekzandruggen (Aardenburg landt in GMM op `Dekzandrug`) |

### Aanbevelingen voor andere bestanden (niet zelf doorgevoerd)

- **`maatregelen.yaml`, vorm poel:** Nisse als Zeeuws voorbeeld van oude veedrinkpoelen in
  een heggenlandschap. **Let op de streeknaam:** volgens de provincie Zeeland is een *weel*
  water dat bij een dijk is ontstaan door een dijkdoorbraak, dus een doorbraakkolk en geen
  veedrinkput. De koppeling "Zeeuwse weel/drinkput" in `UITBREIDING_LANDELIJK.md` §2A klopt
  daarom niet; een weel hoort bij `overslaggronden` (wiel, kolk). `maatregelen.yaml` noemt
  het woord niet en dat is goed zo. Voor gidsartikel U6: in ABN "drinkpoel".
- **`maatregelen.yaml`, bomenrij/laan:** dijkbeplanting met populieren en struweel op
  binnendijken (Zak van Zuid-Beveland, West Zeeuws-Vlaanderen), altijd met de
  waterschapsregels erbij.
- **`maatregelen.yaml`, hoogstamboomgaard:** in de Zak van Zuid-Beveland liggen veel
  fruitboomgaarden op de hogere, drogere gronden (de bron zegt niet of dat hoogstam is).
- **Match:** zie de GMM-aanbevelingen onderaan; het Zeeuwse zeekleigebied krijgt nu
  bijna altijd `gmm/onbekend`.

### Niet kunnen verifiëren

- **Elzenmeten**: geen bron gevonden. Niet verwerkt.
- **Heggen op kreekruggen** in het algemeen: de provincie noemt het heggenlandschap alleen
  rond Nisse (dat in NSN wel op `Kreekrug` landt). De zin is daarom tot Nisse beperkt.
- **Hoogstamboomgaarden op kreekruggen**: de bron noemt fruitboomgaarden op de hogere
  gronden, zonder hoogstam. Het bestaande advies bij `kreekrug` (hoogstamboomgaard of
  erfsingel) is niet aangepast.
- **Stichting Landschapsbeheer Zeeland / Handboek Zeeuwse landschapselementen**: geen
  inhoudelijk document gevonden.
- **Schouwen-Duiveland, Tholen, Noord-Beveland**: geprikt (Zeekleivlakte, Kreekbedding),
  maar geen gebiedseigen bron gelezen.

---

## Noord-Brabant

### Geraadpleegde documenten

| Titel | URL |
|---|---|
| RCE, *Panorama Landschap - Meierij* | https://kennis.cultureelerfgoed.nl/index.php/Panorama_Landschap_-_Meierij |
| RCE, *Panorama Landschap - Eindhoven en de Kempen* | https://kennis.cultureelerfgoed.nl/index.php/Panorama_Landschap_-_Eindhoven_en_de_Kempen |
| RCE, *Panorama Landschap - De Peel* | https://kennis.cultureelerfgoed.nl/index.php/Panorama_Landschap_-_De_Peel |
| RCE, *Panorama Landschap - Maasvallei* (Maasheggen, Maasterrassen) | https://kennis.cultureelerfgoed.nl/index.php/Panorama_Landschap_-_Maasvallei |
| Kenniscentrum Immaterieel Erfgoed Nederland, *Maasheggenvlechten* (Inventaris) | https://immaterieelerfgoed.nl/en/maasheggenvlechten |
| Nationale UNESCO Commissie, *De Maasheggen* | https://unesco.nl/mens-biosfeergebieden/de-maasheggen-unesco-biosfeergebied |
| RCE, juryrapport Landscape Award of the Council of Europe 2026 (Maasheggen) | https://www.cultureelerfgoed.nl/documenten/2025/01/01/juryrapport-european-landscape-award-2026 |

**Niet opgehaald:** de provinciale *Uitwerking gebiedspaspoorten* en de VRN2021-pagina
Maasheggengebied gaven een 404; de Cultuurhistorische Waardenkaart is alleen als
kaartlaag beschikbaar. Brabants Landschap (ErvenPlus) is niet inhoudelijk geopend. Een
WUR-rapport (edepot 318097) is een scan zonder tekstlaag.

### Wat klopte

- `es` / `esdek_oud_bouwland`: het ontstaan door plaggenbemesting en de bolle vorm gelden
  ook in Brabant (RCE: "karakteristieke bolle vorm").
- `dekzandvlakte`, `beekdal_zand_leem`: dekzandruggen, beekdalen en natte laagtes wisselen
  elkaar af; bevestigd voor Meierij en Kempen.

### Verrijkt

| Entry | Wat |
|---|---|
| `fgr/hogere_zandgronden` | Meierij en Kempen: dekzandruggen, beekdalen en natte laagtes, bolle akkers op de beekdalranden, populieren langs wegen en perceelranden; de Peel als jong ontginningslandschap met rechte wegen en grote open ruimtes |
| `nsn/es`, `gmm/esdek_oud_bouwland` | Brabantse bolle akkercomplexen op de randen van de beekdalen en de dekzandruggen; in de Peel kampen omgeven door houtwallen of heggen. Advies aangevuld: houtwal of heg rond een kleine kamp |
| `nsn/dekzandvlakte`, `gmm/dekzandvlakte` | Meierij: populieren langs wegen en perceelranden door het voorpootrecht, hout vooral voor klompen; Peel: bij de ontginning berken langs perceelranden en wegen. Nieuw advies: bomenrij langs weg of perceelrand, van oudsher vaak populieren |
| `nsn/beekdal_zand_leem` | Oudste dorpen en akkers op de randen van de beekdalen (Meierij, Kempen); elzensingels bij de beekdalen in de Peel |
| `fgr/rivierengebied`, `nsn/restgeul`, `nsn/rivierterras_zand`, `gmm/beekdalbodem` | **Maasheggen** in de uiterwaarden bij Boxmeer: kleine weilanden tussen dichte heggen en houtsingels, veelal meidoorn; veekering, brand- en geriefhout, remden bij hoogwater het water af. Advies: gevlochten meidoornheg rond het weiland |
| `gmm/loss_glooiing_plateau` | Waarschuwingszin voor de `Plateau-achtige storthoop` bij Cuijk en Sambeek |

Over de populieren: historisch ging het vooral om gekweekte populieren voor de
klompenmakerij. Het advies noemt daarom geen soort ("een bomenrij, van oudsher vaak
populieren") en stuurt niet naar een cultivar.

### Aanbevelingen voor andere bestanden (niet zelf doorgevoerd)

- **`maatregelen.yaml`, laan/bomenrij (regiovariant Meierij):** "In de Meierij staan van
  oudsher populieren langs wegen en perceelranden, door het voorpootrecht"; en Peel:
  "langs perceelranden en ontginningswegen meestal berk".
- **`maatregelen.yaml`, houtwal (regiovariant Peel):** kampontginningen omgeven door
  houtwallen of heggen.
- **Match:** `Plateau-achtige storthoop` hoort bij `gmm_antropogeen` (zie onderaan).

### Niet kunnen verifiëren

- **Zandpaden met eikenrijen**: de RCE-pagina's noemen laanbeplanting langs rechte
  ontginningswegen (Kempen) en in de ruilverkaveling De Scheeken (Meierij), maar geen
  eikenrijen langs zandpaden. Niet verwerkt.
- **Wijst en de Peelrandbreuk**: bevestigd door RCE (*Panorama Landschap - De Peel*: kwel
  langs de breuk, ten westen van Uden goed zichtbaar; drie wijstgebiedjes bij Uden zijn
  aardkundig monument). Maar Uden landt in NSN op `Es` en bij Mariaheide op
  `Dekzandvlakte`; er is geen eigen kaartwaarde waarop de wijstzin zou landen zonder
  heel Brabant te raken. Daarom niet in de yaml gezet. Geschikt voor een gidsartikel.
- **Datering van het voorpootrecht** ("vanaf het eind van de vijftiende eeuw") komt uit een
  zoekfragment van Brabants Erfgoed; niet geopend en daarom weggelaten.
- **West-Brabant** (Zundert, Klundert) en de **Brabantse Wal**: geprikt, niet apart
  onderzocht.

---

## Limburg (aanvulling Noord en Midden)

### Geraadpleegde documenten

| Titel | URL |
|---|---|
| RCE, *Panorama Landschap - Maasvallei* (Maasterrassen, oude meanders, rivierduinen, uiterwaarden) | https://kennis.cultureelerfgoed.nl/index.php/Panorama_Landschap_-_Maasvallei |
| Reeds geverifieerde Zuid-Limburg-bronnen | zie `docs/VERIFICATIE_maatregelen.md` |

Het **Landschapskader Noord- en Midden-Limburg** is niet gevonden als lees- of ophaalbaar
document; wel de onderliggende studie van Renes (1997, DLO-Staring Centrum), alleen via een
zoekfragment. De IKL-website gaf een certificaatfout. Voor Noord- en Midden-Limburg steunt
deze ronde daarom op RCE *Panorama Landschap - Maasvallei*.

### Wat klopte

- `rivierterras` / `rivierterras_zand`: trap van terrassen, droog en grindrijk; bevestigd.
- Zuid-Limburg (`heuvelland`, `lossplateau`, `losshelling`, `kalkhelling`, `beekdal`,
  `rivierterras`): niet opnieuw bekeken; geen gat gevonden in de steekproef.

### Verrijkt

| Entry | Wat |
|---|---|
| `nsn/rivierduin`, `gmm/rivierduin_donk` | Rivierduinen langs de Maas liggen juist aan de oppervlakte, aan weerszijden van de rivier (Groeningse en Vortumsche Bergen); grootste gebied Nationaal Park De Maasduinen op de oostoever. Dit corrigeert de indruk uit de bestaande tekst dat rivierduinen altijd onder veen en klei begraven liggen |
| `nsn/restgeul` | Oude Maasmeanders bij Elsteren, Well, Wanssum, Ohé en Laak en Stevensweert |
| `nsn/rivierterras_zand`, `gmm/rivierterras`, `fgr/rivierengebied` | Maasdal in drie niveaus; dorpen in een rij op de hogere terrassen, oude akkers in complexen, lage gronden wei- en hooiland |

### Aanbevelingen voor andere bestanden (niet zelf doorgevoerd)

- **`maatregelen.yaml`, vlechtheg:** zie de extra verificatietaak; `past_bij` mist de
  NSN-waarden waarop het Maasheggengebied werkelijk landt.

### Niet kunnen verifiëren

- **Kampen in Noord-Limburg**: alleen via zoekfragmenten uit bestemmingsplannen
  ("velden en kampen respecteren"); niet verwerkt.
- **Heggen op de Maasterrassen in Limburg** (zoekfragment: "graslandpercelen gescheiden
  door forse houtsingels"): niet geopend; de heggenzin is beperkt tot het Maasheggengebied
  bij Boxmeer.

---

## Extra verificatietaak

### A. Vlechtheg / Maasheggen (`maatregelen.yaml`, vorm `vlechtheg`)

| Claim in de yaml | Oordeel | Bron |
|---|---|---|
| "Maasheggen langs de Maas in het Land van Cuijk" | **Klopt.** RCE: "het Maasheggengebied in de uiterwaarden bij Boxmeer"; KIEN: uiterwaarden van de Maas bij Cuijk, Gennep en Boxmeer; UNESCO-pagina: programmamanager bij de gemeente Land van Cuijk | RCE Maasvallei; KIEN; unesco.nl |
| "op de grens van Noord-Brabant en Limburg" | **Deels.** Het biosfeergebied en alle genoemde partners liggen in Noord-Brabant (Land van Cuijk); alleen KIEN noemt ook Gennep (Limburg) als plek waar het vlechten weer opleefde. Voorstel: "in het Land van Cuijk (Noord-Brabant), in de uiterwaarden van de Maas bij Boxmeer" | idem |
| "sinds 2018 een UNESCO-biosfeergebied" | **Klopt.** De Nationale UNESCO Commissie noemt de Maasheggen het oudste Nederlandse Mens- en Biosfeergebied (sinds juli 2018) | unesco.nl |
| "het Maasheggenvlechten staat op de lijst van immaterieel erfgoed" | **Klopt, maar onduidelijk geformuleerd.** Het staat sinds **maart 2017** op de *Inventaris Immaterieel Cultureel Erfgoed Nederland* (KIEN). Het staat **niet** op een UNESCO-lijst; de UNESCO-pagina meldt dat het een van vijf elementen is die de Raad voor Cultuur heeft voorgedragen voor mogelijke inschrijving. Voorstel: "staat sinds 2017 op de Nederlandse Inventaris Immaterieel Cultureel Erfgoed" | KIEN; unesco.nl |
| "haag van vooral meidoorn of sleedoorn" | **Deels.** KIEN: alleen levend materiaal, "bij voorkeur meidoorn"; RCE: "veelal meidoorn". Sleedoorn wordt in deze bronnen niet genoemd. Voorstel: "vooral meidoorn" | KIEN; RCE |
| Techniek: stammen schuin ingezaagd, neergebogen, gevlochten | **Klopt.** KIEN: de stammen schuin inkappen met een verbinding van minstens ongeveer 1,5 cm, ongeveer 80 graden neerbuigen en tussen palen vlechten (palen om de ongeveer meter, vlechthoogte ongeveer 1,2–1,3 m) | KIEN |
| "beginnen met vlechten als de struiken ongeveer drie meter hoog zijn" | **Niet geverifieerd.** KIEN begint met "radicaal snoeien" zodat de vlechter bij de takken kan, zonder hoogtemaat | – |
| Functie veekering | **Klopt**, met aanvulling. RCE: veekering, maar ook brand- en geriefhout; de heggen remden bij hoogwater het water, zodat meer slib bezonk. Verval na de komst van prikkeldraad in de jaren twintig | RCE |

**`past_bij` sluit niet aan op de kaart.** In het Maasheggengebied landen de punten in NSN
op `Restgeul` (3 van 6), `Rivierterras zand`, `Rivierduin` (dorpsranden) en `Water`, en in
FGR deels op `Hogere zandgronden` (Vierlingsbeek). De huidige lijst
(`uiterwaard, rivierkom, rivierterras_klei, rivierterras, stroomrug_oeverwal,
overslaggronden`) bevat **geen enkele** daarvan; `rivierterras` (Lg7) is een Zuid-Limburgs
label. Aanbeveling: voeg in elk geval `restgeul` en `rivierterras_zand` toe, overweeg
`rivierduin`, en draai daarna `tests/test_vormen_uitbreiding.py`. Let op: `rivierterras_zand`
landt ook in Winterswijk (zie deel 2), dus controleer of de vlechtheg daar niet te hoog
scoort.

### B. Poel (`maatregelen.yaml`, vorm `poel`)

Gecontroleerd tegen RAVON, *Helpdesk: poel aanleggen*
(https://www.ravon.nl/thema/helpdesk/poel-aanleggen/).

| Claim | Oordeel |
|---|---|
| "Leg de poel op een zonnige plek" | **Klopt.** RAVON: minstens 50% van de dag directe zon |
| "los van sloten en ander water, dan blijft het water schoner en komen er geen vissen in" | **Klopt.** RAVON: verbindingen met sloten vermijden (vissen eten eieren en larven van amfibieën); niet direct naast een beek (vervuild water en vissen bij overstroming); ook niet te diep graven (meer dan ongeveer 1 m onder de laagste grondwaterstand trekt vis aan) |
| "plant de struiken vooral aan de noordzijde, zodat ze de poel zelf niet beschaduwen" | **Deels; kan misleiden.** De gedachte klopt (zon komt uit het zuiden), maar RAVON noemt de **noordoever** juist de belangrijkste oever, omdat die de meeste zon krijgt; de uitgegraven grond kan daar een warme, zonnige wal vormen. Struiken horen dus niet óp de noordoever, maar op afstand daarachter. Voorstel: "Houd de noordoever zelf open en zonnig en zet struiken op enige afstand aan de noord- of oostkant." |
| "Zet bomen op ruime afstand" | **Klopt**, maar kan concreter: RAVON noemt minstens 10–20 m tot hoog opgaande begroeiing (bladval versnelt verlanding) |
| Onderhoud: schonen eens in de twee tot vijf jaar, steeds een deel; opslag op de zuidoever kort houden | **Klopt in grote lijnen.** RAVON: werk tussen half augustus en half oktober, houd ongeveer de helft open water, schoon nooit alles tegelijk, haal wat oeverstruiken weg bij te veel schaduw maar laat wat dekking staan. Voorstel: de werkperiode half augustus–half oktober toevoegen |
| (ontbreekt) vergunning | RAVON: soms is een vergunning van de gemeente nodig en een ontgrondingsvergunning van de provincie. Een korte zin "vraag bij gemeente en waterschap na of je een vergunning nodig hebt" past bij de toon van de catalogus |

Regionale voorbeelden voor een eventuele regiovariant: oude veedrinkpoelen in het
heggenlandschap rond Nisse (Zeeland) en drinkpoelen in het Maasheggengebied
(unesco.nl). Zie hierboven bij Zeeland over het woord *weel*.

### C. Vaste invasieve-soortenlijst (`plantwijs/services/advies.py`, `_INVASIEF_BEKEND`)

Bron: J.L.C.H. van Valkenburg, E. Boer, H. Duistermaat en E.J. Al, *Invasieve houtige
planten in Nederland. Veldgids* (NVWA, met Naturalis en Staatsbosbeheer; colofon september
2022), https://repository.naturalis.nl/pub/800262/invasieve-houtige-planten-in-nederland.pdf.
De gids beschrijft 45 houtige soorten(groepen) die in bossen en struwelen prioriteit hebben.
Unielijst-status volgens dezelfde gids en Stb. 2021, 381 (nationaal handelsverbod hemelboom).

**Klopt de selectie?** Ja. Alle vijf soorten staan in de NVWA-veldgids:
Amerikaanse vogelkers, pontische rododendron, Amerikaans krentenboompje, robinia en
Amerikaanse eik.

**Te streng?** Robinia en Amerikaanse eik rekent de gids tot de soorten die je moet
"beheersen": ze hebben voor de eigenaar economische waarde, maar moeten zich niet buiten de
percelen verspreiden. In een stadstuin is het risico kleiner dan bij een bosrand, dus
strikt genomen is uitsluiten streng. In de praktijk maakt het niets uit: de dataset geeft
beide 20–30 m hoog, dus ze vallen al weg door de hoogtegrens van 12 m (Amerikaanse
vogelkers, 5–15 m, ook). De lijst werkt nu feitelijk alleen voor het Amerikaans
krentenboompje (6–8 m) en de pontische rododendron (3–5 m). **Advies: houden zoals het is.**

**Mist er iets?** In de huidige data niet. Het filter laat alleen `inheems` en
`ingeburgerd` door, en van de 13 soorten met `status_nl = ingeburgerd` haalt naast de twee
genoemde alleen *Prunus mahaleb* (weichselboom, 5–10 m) de selectie. Die staat niet in de
NVWA-gids. De bekende tuinsoorten uit de gids hebben in de dataset de status `exoot` of
geen status, en vallen daardoor al weg: hemelboom, rimpelroos, vlinderstruik, laurierkers,
mahonie, dwergmispel, azijnboom en Canadese kornoelje. Als de statuskolom ooit verandert
of wordt aangevuld, glippen ze er wel door. Aanbevolen om **defensief** toe te voegen:

- `ailanthus altissima` (hemelboom): staat op de **Unielijst**. Verkoop, kweek en bezit
  zijn verboden en er geldt een nationaal handelsverbod. Dit is de enige soort die je om
  juridische redenen nooit mag aanraden.
- `rosa rugosa`, `prunus laurocerasus`, `buddleja davidii`, `rhus typhina`,
  `cornus sericea` en `berberis aquifolium` (in de dataset als `mahonia aquifolium`, dus
  beide namen opnemen). Allemaal NVWA-gids, allemaal gangbaar in tuinen. Rimpelroos,
  Amerikaanse vogelkers en pontische rododendron worden in `context_descriptions.yaml` bij
  de duinen al als woekeraars genoemd, dus dit sluit daarop aan.
- `symphoricarpos albus` (sneeuwbes) staat als `ingeburgerd` in de data en in de gids; hij
  valt nu weg door de minimumhoogte van 3 m.

**Technische kanttekening:** `wet_norm` neemt de eerste twee woorden van de
wetenschappelijke naam. Voor hybriden zoals *Aronia × prunifolia* (ook in de gids) wordt
dat `aronia ×`; zo'n soort matcht dan nooit. Niet urgent: de soort staat niet als
inheems of ingeburgerd in de data.

---

## Aanbevelingen voor de match (niet zelf doorgevoerd; `match` is buiten mijn werkterrein)

In volgorde van impact:

1. **`gmm/getijdenvlakte_kwelder`: voeg `"getij-afzetting"` en `"getij-kreek"` toe** en
   haal `"vlakte van getijde-"` weg bij `gmm/komvlakte`. Dan krijgen Goeree, de Hoeksche
   Waard, Voorne, Tholen, Walcheren en Schouwen een passend verhaal in plaats van
   `onbekend`. Controleer de volgorde: `komvlakte` staat boven `getijdenvlakte_kwelder`.
2. **`gmm/loss_glooiing_plateau` vangt `Plateau-achtige storthoop`** via `"plateau"`. Zet
   `"storthoop"` in `gmm_antropogeen` en zorg dat die eerst wint, bijvoorbeeld met
   `match_exact: ["plateau-achtige storthoop"]` bij `gmm_antropogeen` (exact wint van
   deeltekst). Daarna kan de waarschuwingszin in het lössverhaal weer weg.
3. **`Rivierdalbodem` landt op `beekdalbodem`.** Beter bij `gmm/uiterwaard`, bijvoorbeeld met
   `match_exact: ["rivierdalbodem"]`. De tekstcorrectie in `beekdalbodem` kan dan blijven of
   weg.
4. **`Getij-inversierug`** (Walcheren, Nisse) heeft geen GMM-tegenhanger. Er is geen
   GMM-entry voor kreekruggen; `"inversierug"` zou het best passen bij een nieuwe entry of,
   als noodoplossing, bij `getijdenvlakte_kwelder`.
5. **`Getij-oeverwal`** (Klundert) krijgt het rivierverhaal. Een `match_exact` naar
   `getijdenvlakte_kwelder` is beter.
6. **GMM `Restgeul`, `Boezemland`, `Vlakte ontstaan door afgraving en/of egalisatie`**
   landen op `onbekend`. `"restgeul"` past bij `gmm/uiterwaard` of een nieuwe entry;
   `"afgraving"` en `"egalisatie"` passen bij `gmm_antropogeen`, maar let op: dan wint dat
   ook van de `strandwal_strandvlakte`-treffer bij "afgraving ... van duinen of
   strandwallen". Die waarde moet dan via `match_exact` blijven waar hij nu staat.

---

## Validatie

- YAML parseert; 91 entries, alle zeven verplichte velden gevuld; `versterken` per entry
  3–6 adviezen (geen entry boven 6).
- Structuurvelden (`id`, `match`, `match_exact`, `titel`, volgorde) ongewijzigd.
- Soortnamen: geen nieuwe; alleen namen die al in het bestand stonden. "Braam" bewust
  weggelaten (niet in de dataset).
- Testsuite: `.venv\Scripts\python.exe -m pytest tests -q` → **326 passed**.
- Werkwijze puntsteekproef: script met `sys.path` naar de projectmap en
  `PYTHONIOENCODING=utf-8`; een meerregelig `python -c` werkt niet in Windows PowerShell 5.1
  (het script moet dan als bestand). `context.entry_id(categorie, waarde)` is handig om
  te zien op welk verhaal een kaartwaarde landt.
