# Open modelvragen

Overgenomen uit `csor-testing/model_herwerking/ontologie/csor-model.ttl` (versie 2026-11-18), waar ze
als `skos:editorialNote` op de betrokken klasse of property stonden. `csor.ttl` bevat ze bewust niet:
de ontologie bevat enkel wat beslist is.

Werkwijze: een vraag verdwijnt hier zodra er een beslissing is en `csor.ttl` (en zo nodig
`csor-criteria.ttl`) aangepast is. Noteer de beslissing in `CHANGELOG.md`. De verwijzingen
("voorbeelden/…", "bevinding N", "csor_iadopt.md") slaan op `csor-testing/model_herwerking/`.

62 vragen over 29 termen. Vier vragen komen uit de review van de analysedocumenten (`documents/REVIEW.md`, 2026-12-11).

## `csor:ParameterAspect`

- [ ] Identificatie: een parameteraspect heeft geen skos:notation, csor:symbool of skos:definition, terwijl parameter, variabele, aspect, dimensie en soort waardebepaling wel een notation en symbool hebben. Krijgt het parameteraspect een eigen notation/symbool? (voorbeelden/parameteraspecten, bevinding 1)
- [ ] Label: het skos:prefLabel is samengesteld uit het symbool van de parameter, de soort waardebepaling, de drager en het label van het aspect (bv. '44DDT (standaard in water): vracht per tijd'). Het label herhaalt informatie uit de relaties en mengt een symbool met voluit geschreven labels. Heeft een parameteraspect een eigen label, of wordt het afgeleid uit de relaties? (voorbeelden/parameteraspecten, bevinding 2)
- [ ] Eenheid: de toegelaten eenheden hangen aan het aspect (csor:toepasbareEenheid op csor:KwantificeerbaarAspect), niet aan het parameteraspect. Moet een parameteraspect de eenheden kunnen beperken, of een voorkeurseenheid hebben? (voorbeelden/parameteraspecten, bevinding 3)
- [ ] Dimensieconflicten: 22 parameteraspecten combineren een eigenschap-variabele met een grootheid van een andere dimensie (csor_iadopt.md §9.4), bv. PAS_7189 'T (standaard in water): massaconcentratie', PAS_7185 'EC (standaard in water): massaconcentratie', PAS_1890 'Vol (standaard in water): massa', PAS_5120 'Vol (standaard in regen): lengte', PAS_560 'FColi (standaard in water): turbiditeit', PAS_568 'QI (standaard in water): turbiditeit'. Op 2026-11-16 zijn er daarvan 21 nog actief; PAS_7181 (pH, massaconcentratie) is intussen deprecated. De meeste zitten in het blok PAS_71xx-79xx, wat wijst op een batch die standaard een massaconcentratie of massaverhouding toevoegde. Rechtzetten of verwijderen (open punt I7); niets staat in productie, dus deprecatie is niet nodig. (definities, bevinding 41)

## `csor:heeftParameterAspect`

- [ ] Richting: de relatie wordt in beide richtingen opgeslagen (csor:heeftParameter op het parameteraspect en csor:heeftParameterAspect op de parameter), beide in de parameteraspect-graph. Welke richting is de bron en welke is afgeleid (bv. via owl:inverseOf-inferentie bij publicatie)? (voorbeelden/parameteraspecten, bevinding 4)
- [ ] Ontbrekende of ongebruikte koppelingen: 61 parameters hebben geen parameteraspect en 15 eenheden geen kwantificeerbaar aspect, terwijl de restricties er minstens één eisen. csor:eionetDD en csor:classificatielijst hebben nul instanties: vullen of schrappen? (definities, bevinding 40)

## `csor:symbool`

- [ ] Uniciteit: parameter P_580 en variabele V_403 hebben hetzelfde symbool (44DDT), hoewel de parameter drager en soort waardebepaling toevoegt. Bij afgeleide parameters verschilt het symbool wel van dat van de variabele (DDT t, OCP t, DDT_2 Som). Moet een symbool uniek zijn per klasse, of over de klassen heen? (voorbeelden/parameteraspecten, bevinding 5)
- [ ] Niet uniek voor parameters: 928 parametersymbolen komen meer dan eens voor (bv. 'Cdazon' voor P_1163 Chloridazon in water en P_3673 Chloridazon in vaste deel van de aarde, en ook voor de variabele V_770 Chloridazon), en bij 3762 van de 4593 parameters is het symbool gelijk aan dat van de variabele. Het symbool identificeert een parameter dus niet. In alle andere klassen is het wel uniek. (definities, bevinding 36)

## `csor:verkorteNotatie`

- [ ] Afbakening: bij P_580 zijn skos:altLabel, csor:verkorteNotatie en het skos:prefLabel van de variabele identiek ('pp'Dichloordifenyltrichloorethaan'). Wat is het onderscheid tussen deze drie, en is csor:verkorteNotatie als aparte property nodig naast skos:altLabel? (voorbeelden/parameteraspecten, bevinding 6)
- [ ] Volledig afleidbaar en verkeerde range: de waarde is in alle 4593 gevallen het label van de variabele, gevolgd door het label van de soort waardebepaling als die niet 'standaard' is. Opslaan is dus overbodig. Bovendien zijn alle waarden taalgebonden (@nl), terwijl de range xsd:string is. (definities, bevinding 39)

## `csor:eea`

- [ ] Formaat: V_403 heeft csor:eea '200- 024-3' (met spatie). Leg het formaat van de waarde vast (EC-nummer en/of EEA-code), zodat het met een patroon te valideren is. (voorbeelden/parameteraspecten, bevinding 7)
- [ ] Twee betekenissen: 120 van de 176 waarden zijn EC-nummers (NNN-NNN-N), de andere zijn EEA-codes. Die EEA-codes verschillen per fractie of vorm en staan op 10 parameters met een andere code dan hun variabele (bv. 'Zuurstof verzadiging': parameter 3131-01-9, variabele 3132-01-2; 'Koolstof organisch opgelost in water': 'EEA_3133-05-9' met prefix). Voorstel: een EC-nummer-property op de variabele en een aparte EEA-code-property op de parameter. (definities, bevinding 38)

## `csor:ParameterAfleidingVeelterm`

- [ ] Identiteit: AFL_88 (doel P_290 'DDT, totaal') en AFL_80 (doel P_7 'DDT_2') hebben exact dezelfde termen (24DDT, 44DDD, 44DDE, 44DDT, alle met factor 1). Zijn P_290 en P_7 dan dezelfde grootheid? Moet een afleiding uniek zijn per verzameling termen? (voorbeelden/parameteraspecten, bevinding 8)
- [ ] Context: P_290 heeft twee afleidingen, AFL_29 (2 termen) en AFL_88 (4 termen, 'MKN'). Het toepassingskader staat alleen in het label. Hoe wordt de context of geldigheid van een afleiding expliciet gemodelleerd? (voorbeelden/parameteraspecten, bevinding 9)
- [ ] Niveau: afleidingen bestaan op parameterniveau. Of de som geldt voor concentratie, vracht of beide, en in welke eenheid de termen opgeteld worden, staat nergens. Hoort een afleiding op het niveau van het parameteraspect, of geldt ze impliciet voor alle aspecten van de doelparameter? (voorbeelden/parameteraspecten, bevinding 10)
- [ ] Status: een afleiding is geen subklasse van skos:Concept en heeft geen skos:inScheme of skos:notation, terwijl ze wel een eigen IRI heeft (/id/concept/csor/parameterAfleiding/AFL_x). Het padsegment staat in camelCase, de andere in kleine letters (/kwantificeerbaaraspect/). Is een afleiding een concept in een codelijst of een ander soort resource? (voorbeelden/parameteraspecten, bevinding 11)
- [ ] Definitie: bij alle tien de onderzochte afleidingen is skos:definition gelijk aan skos:prefLabel. De definitie voegt daardoor niets toe; de inhoud zit enkel in de termen. (voorbeelden/parameteraspecten, bevinding 12)
- [ ] Doel en bron van een som: rond PFHxS totaal bestaan zes PFAS-sommen die grotendeels in elkaar passen (AFL_34 ⊂ AFL_70 ⊂ AFL_37 ⊂ AFL_36); AFL_11 en AFL_36 tellen allebei 43 termen maar verschillen in 3. De labels beschrijven de samenstelling, niet waarom de som bestaat. Hoe leg je het doel of de bron (regelgeving, EFSA) van een afleiding vast? (voorbeelden/parameteraspecten, bevinding 16)

## `csor:verplicht`

- [ ] Semantiek: in 9 van de 10 onderzochte afleidingen is elke term verplicht false; enkel AFL_11 heeft 6 verplichte termen (de 'totaal'-parameters), wat ook in het label staat. Wanneer is een som geldig als geen enkele term verplicht is: bij minstens één gemeten term, bij een minimum aantal? Hoe worden waarden onder de rapportagegrens behandeld? (voorbeelden/parameteraspecten, bevinding 13)

## `csor: (ontologie)`

- [ ] Deprecatie: elk concept draagt expliciet owl:deprecated false. Wordt enkel true vermeld en false als default beschouwd? Zolang niets in productie staat, worden foute of overbodige concepten gewoon aangepast of verwijderd; owl:deprecated, csor:geldigTot en een vervangingsrelatie zijn pas nodig na publicatie. (voorbeelden/parameteraspecten, bevinding 14)
- [ ] Schema-definities: de skos:definition van de conceptschema's in de codelijst-repo's (bv. variabele: 'Een variabele is een kenmerk dat geobserveerd kan worden, ...', met typfout 'obeservatie') zijn de klassedefinities van de huidige praktijk. Ze moeten samen met de klassedefinities in dit bestand bijgewerkt worden. (definities, bevinding 30)
- [ ] Kardinaliteiten in de ontologie: het SSN/SOSA-project heeft in zijn csor.ttl (2026-09-30) de kardinaliteitsrestricties vervangen door owl:someValuesFrom en owl:allValuesFrom, met owl:FunctionalProperty voor 'hoogstens één'. Reden: de ontologie definieert en valideert niet; wie CSOR-concepten gebruikt, kreeg anders gesloten-wereld-SHACL opgelegd. Volledigheidscontroles horen in de SHACL-profielen per codelijst. Deze werkversie behoudt de kardinaliteiten, omdat validate_file er de shapes voor het register uit genereert. Kiezen: kardinaliteiten in de ontologie, of in aparte profielen? (definities, bevinding 46)
- [ ] SOSA-gebruik: in de SSN/SOSA-voorbeelden is het parameteraspect het object van sosa:observedProperty en getypeerd als sosa:Property en csor:ParameterAspect (bv. PAS_1838 in waterkwaliteit/nieuw_model/afvalwater_debieten). De eenheid staat op het resultaat, methode en toestel op de observatie. Statistieken voor normen (maximum, jaargemiddelde) komen niet als nieuwe CSOR-parameteraspecten maar als I-ADOPT-variabele met iadopt:StatisticalModifier bovenop het parameteraspect (csor_iadopt.md §6.4, open punt I5). (definities, bevinding 47)

## `csor:heeftAfleiding`

- [ ] Somparameter zonder afleiding: P_2237 'Totaal perfluorhexaansulfonzuur (lineair+vertakt)' is een som van twee isomeervormen maar heeft geen csor:heeftAfleiding. P_2245 'PFHxS vertakt' heeft als label '= PFHxStotaal - PFHxS in vaste deel van de aarde': een verschil-afleiding in een label. Wanneer moet een samengestelde variabele of parameter een afleiding hebben, en is een verschil (factor -1) toegelaten? (voorbeelden/parameteraspecten, bevinding 15)

## `csor:SoortWaardebepaling`

- [ ] Eluaat: P_4237 heeft drager 'vaste deel van de aarde' en soort waardebepaling 'Eluaat LS10'. Het eluaat is een vloeistof gewonnen uit de vaste stof; de soort waardebepaling staat ook in label en symbool van de parameter. Is een eluaat een soort waardebepaling (methode), een drager (medium), of een combinatie? (voorbeelden/parameteraspecten, bevinding 17)
- [ ] Gemengde waardenlijst (gecorrigeerd na integratie van csor_iadopt.md §5.4 en §9.2): de soort waardebepaling is een beperking (fractie of vorm). Op hun plaats: standaard (1 waarde, 3634 parameters) en fractie of vorm (28 waarden, 465 parameters). Grensgeval: voorbehandeling (15 waarden, 341 parameters, bv. Eluaat LS10). Niet op hun plaats: ecotoxicologisch eindpunt of duur (21 waarden), project (8), analysemethode (2, GC-MS en LC-MS: sosa:usedProcedure), staalnametoestel (1, pesticiden sampler: 45 parameters), statistiek (1) en berekening (1). Open punt I4: deze waarden verwijderen of naar de juiste plaats verhuizen; een parameter die enkel daarin verschilt, gaat op in de algemene parameter. Niets staat in productie, dus een vervangingsrelatie (dcterms:isReplacedBy) is niet nodig. (definities, bevinding 28)
- [ ] Definitie in de analysedocumenten: *Conceptuele definities CSO Register* definieert de soort waardebepaling als "de manier (of groep van compatibele manieren) waarop een waarde wordt toegekend". Volgens die lezing zijn analysemethodes (GC-MS, LC-MS) en 'berekening' wel correcte soorten waardebepaling. `csor.ttl` definieert de soort waardebepaling als een beperking (fractie of vorm) en verwijst methodes naar sosa:Procedure. Kiezen: de documenten volgen (criteria `swb-analysemethode` en `swb-project` versoepelen) of de strengere lijn behouden (en de documenten bijwerken). (documents/REVIEW.md §3.2)

## `csor:KwantificeerbaarAspect`

- [ ] Referentiebasis: KWA_110 'massaverhouding per droge stof' en KWA_3 'massaverhouding' hebben dezelfde natuurkundige dimensie (ND_3) en referentie-eenheid (E_26); het verschil is de basis van het monster, niet de grootheid. Hoort de basis (droge stof, natte stof) in het aspect, of krijgt ze een eigen plaats in het model? (voorbeelden/parameteraspecten, bevinding 18)
- [ ] Dubbele kenmerken: 11 begrippen staan zowel als variabele als als kwantificeerbaar aspect geregistreerd, met hetzelfde label: Bezinkbare stoffen, Debiet, Geleidbaarheid, Hardheid, Inwonersequivalent, Lengte, Neerslag, Redox potentiaal, Temperatuur, Turbiditeit, Volume. Alle 11 variabelen zitten in de collection fysische_eigenschappen en hebben samen 21 parameters. Volgens de definities zijn het grootheden. Bredere telling in csor_iadopt.md §9.1: 32 variabelen met rol 'eigenschap', 15 'eigenschap met methode of conditie', 3 'eigenschap met statistiek'. (definities, bevinding 26)
- [ ] Aspecten die geen zuivere grootheid zijn (csor_iadopt.md §9.4): KWA_15 'geen' (34 parameteraspecten), KWA_103 'massa per filter' (27, noemt een staalnametoestel), KWA_22 'neerslag' (fenomeen), KWA_18 'bezinkbare stoffen' (ding), KWA_10 'debiet (vracht)' (dimensie volume: een volume over een periode, geen debiet; voorstel: 'geloosd volume'), KWA_24 'molvracht' (dimensie mol). Bij 9 aspecten noemt het label een element of verbinding maar ontbreekt csor:uitgedruktIn: KWA_44, 52, 53, 71, 77, 78, 122, 131, 144 (bv. KWA_44 'massaconcentratie ammonium', KWA_144 'massaverhouding stikstof'). (definities, bevinding 42)

## `csor:kwantificeerbaarAspectType`

- [ ] Waardenbereik: twee waarden in het register, INDIVIDUELE_OBSERVATIE (117 aspecten) en VRACHT (22). De ene beschrijft de aard van de grootheid, de andere de aard van de waarneming; ze sluiten elkaar niet uit. Wat betekent elke waarde, en is één property met twee waarden het juiste model? (voorbeelden/parameteraspecten, bevinding 19)

## `csor:Variabele`

- [ ] Indeling: de 4 skos:Collections (chemische_stoffen 1242, groepsparameters 443, fysische_eigenschappen 142, bio_indicatoren 72) delen de 1899 variabelen exact op: elke variabele zit in precies één collection. Dat is een verplichte, exclusieve classificatie. Hoort die indeling in het model (eigenschap of subklasse van csor:Variabele), zodat ze gevalideerd kan worden? (inventaris, bevinding 20)
- [ ] Typering van variabelen: het register onderscheidt stoffen, stofgroepen en organismen nu enkel via collections die niet zuiver scheiden (bevindingen 20 en 23). Voorstel: de deelklassen csor:Stof, csor:Stofgroep en csor:Organisme (sectie I-ADOPT-ALIGNERING) in het register gebruiken, met variabele_rol.csv als eerste indeling, en voor organismen een taxonverwijzing toevoegen (open punten I2 en I8). (definities, bevinding 48)
- [ ] Collections in het schema: elke collection heeft skos:inScheme naar het variabele-schema en telt mee bij de 1903 resources van dat schema. Bewust? (inventaris, bevinding 21)
- [ ] Hiërarchie: slechts 3 variabelen hebben skos:broader, met twee betekenissen: isomeer naar som (V_387 → V_2 alfa+beta+gamma+delta HCH) en stof of som naar stofgroep (V_962 PFOS en V_1434 → V_1441 PFAS individueel). Sommen worden elders met parameterafleidingen gemodelleerd. Welke betekenis krijgt skos:broader tussen variabelen? (inventaris, bevinding 22)
- [ ] Tegenspraak tussen indeling en hiërarchie: V_2 (som van 4 HCH-isomeren) zit in chemische_stoffen, V_1436 (PFHxS totaal, ook een som) in groepsparameters; V_1441 PFAS individueel zit in groepsparameters terwijl zijn narrower PFOS in chemische_stoffen zit. (inventaris, bevinding 23)
- [ ] Naamgeving: de collection 'groepsparameters' bevat variabelen, geen parameters; het label van chemische_stoffen bevat een taalfout ('zuivere chemisch stoffen'). (inventaris, bevinding 24)
- [ ] Variabelen buiten de definitie: csor_iadopt.md §9.1 deelt de variabelen in naar rol. Op hun plaats: stof (1224), stofgroep (394), organisme (34). Grensgeval: deeltjes- of materiaalfractie (61), methodegedefinieerde grootheid (35), stof in verkeerde collectie (11), biologisch kwaliteitselement of index (9). Niet op hun plaats: eigenschap (32), eigenschap met methode of conditie (15), testorganisme (13), afgeleide verhouding of rendement (12), bioassay (11), verzamelnaam 'individueel' (10), verschil (6), eigenschap met statistiek (3). Voorstel voor eigenschappen van het medium (temperatuur van water): het ObjectOfInterest is de drager, en de parameter heeft geen variabele; csor:heeftVariabele wordt dan 0..1 in plaats van precies 1. Alternatief uit csor_iadopt.md §7.2: de variabele behouden en per parameteraspect materialiseren dat de drager het ObjectOfInterest is. (definities, bevinding 27)
- [ ] Naamconflict: de CSOR-'variabele' is in I-ADOPT het ObjectOfInterest, terwijl een iadopt:Variable overeenkomt met een csor:ParameterAspect. Voor wie vanuit SOSA of I-ADOPT kijkt, is de naam misleidend. Hernoemen (bv. 'Bestanddeel') is een grote ingreep; de definitie maakt het verschil intussen expliciet. (definities, bevinding 44)
- [ ] Twee lezingen bij water en methodegedefinieerde grootheden: Vochtgehalte (V_2216), Droge stof (V_2115) en Droogrest (V_297) zijn in csor_iadopt.md §9.1 een methodegedefinieerde grootheid met de drager als ObjectOfInterest. Een alternatieve lezing ziet water of droge stof als bestanddeel van de drager (ObjectOfInterest = water, matrix = bodem); de referentiebasis 'per droge stof' van een aspect verwijst dan naar dezelfde variabele. Beide zijn geldige I-ADOPT-beschrijvingen; er moet één gekozen worden. Daarnaast heeft Vochtgehalte een parameter met drager water ('water in water'), wat geen betekenis heeft. (definities, bevinding 45)
- [ ] Dubbele en foute concepten: 5 variabelen zijn dubbel met hetzelfde CAS-nummer (V_2219/V_2068 amosiet, V_2220/V_2067 amisulpride, V_2221/V_2070 anthofylliet, V_2226/V_2088 citalopram, V_2228/V_2089 crocidoliet); 2 noemen hetzelfde mineraal met een ander CAS-nummer (asbestvorm t.o.v. mineraal: V_2218/V_2064 actinoliet, V_2239/V_2208 tremoliet); V_1534-V_1536 zijn tautomeren van 1,2,4-triazool (V_1533); V_2241, V_2242 en V_2243 zijn testconcepten; koolstof (V_47), tetrachloormethaan (V_914) en bis(tribroomdifenoxy)ethaan (V_919) missen een CAS-nummer dat bestaat. (indeling, bevinding 50)
- [ ] Deeltjesfracties: 66 variabelen zijn een deeltjes- of materiaalfractie (PM10, PM2,5, korrelgrootte, zwevende stof, zwarte koolstof, deeltjesaantallen per groottebereik). Ze passen niet strikt in 'stof, stofgroep of organisme(groep)'. Kiezen: een deelklasse Deeltjesfractie naast Stof, Stofgroep en Organisme, of een stofgroep met de afbakening (grootte) als beperking. [Beslist in bevinding 52: de fractie is een beperking; wat overblijft is een materiaal (csor:Materiaal). Lijst: indeling/Materiaal.txt.] (indeling, bevinding 49)
- [ ] Definitie in de analysedocumenten: de drie documenten definiëren een variabele als een "kenmerk dat zou kunnen geobserveerd worden, los van de context" en rekenen fysische eigenschappen (straling, luchtdruk, pH) uitdrukkelijk mee. Het register volgt die lezing (142 variabelen in fysische_eigenschappen). `csor.ttl` definieert een variabele als een ding (stof, stofgroep, organisme, materiaal) en verwijst eigenschappen naar de aspecten. Het Domein-document markeerde Salmonella, Straling, Luchtdruk en pH zelf al met '(??)'. Kiezen: de documenten volgen (eigenschappen blijven variabele) of de strengere lijn behouden (en de documenten bijwerken). (documents/REVIEW.md §3.1)
- [ ] Observatiekenmerken: het Domein-document stelt dat kenmerken van de observatie of het staal (gewicht, volume, diepte, windrichting) geen variabelen zijn. Het register bevat ze nog wel: V_202 Gewicht, V_703 Volume, V_52 Bemonsteringsdiepte. (Windrichting en windsnelheid: zie de volgende vraag.) `csor.ttl` en `csor-criteria.ttl` hebben er geen bestemming voor. Een klasse of bestemming 'Observatiekenmerk' toevoegen (bv. naar sosa:Observation of iadopt:ContextObject), met een criterium? (documents/REVIEW.md §3.3)
- [ ] Wind (deels beslist 2026-12-11, `csor:Fenomeen` in versie 0.3): 'Windrichting' en 'Windsnelheid' worden de variabele 'wind' (een fenomeen) met het aspect 'richting' of 'snelheid'. P_2631 Windrichting heeft al het aspect KWA_94 'hoek'. P_2681 en P_3107 (Windsnelheid vectorieel en scalair) hebben echter het aspect 'neerslag' (dimensie lengte per tijdseenheid), omdat er geen aspect 'snelheid' bestaat. (b) beslist: voorgesteld aspect KWA_148 'snelheid' (voorstellen/kwantificeerbaaraspect.ttl), PAS_4424 en PAS_5109 omgehangen (voorstellen/correcties.ru). Nog open: (c) 'vectorieel' en 'scalair' als beperking of als statistiek (vectorieel gemiddelde)? (e) beslist: E_214 m/s geschrapt bij KWA_22 'neerslag' (voorstellen/correcties.ru); E_77 mm/d blijft. (d) KWA_22 'neerslag' benoemt het fenomeen, niet de grootheid: hernoemen naar bv. 'neerslaghoeveelheid' (dimensie lengte, of lengte per tijd)? (documents/REVIEW.md §3.3)

## `csor:ParameterAfleidingVerhouding`

- [ ] Aspect van een verhouding: de doelparameters 'BZV/N-verhouding in water' en 'BZV/P-verhouding in water' hebben naast het aspect 'geen' ook 'massaconcentratie' en 'vracht per tijd'. Een quotiënt van twee concentraties is dimensieloos; die twee aspecten passen er niet bij. Bovendien zijn teller en noemer deels kenmerken (CZV, BZV5) die volgens de nieuwe definitie geen variabele zijn. (definities, bevinding 31)

## `csor:ParameterAfleidingRWZIRendement`

- [ ] Rendement zonder influent en effluent: een rendement vergelijkt influent en effluent, maar de afleiding heeft één bronparameter (bv. 'Fosfor totaal in water'), zonder onderscheid tussen beide. De rekenregel staat dus niet in de data. Verder hebben 3 van de 5 doelparameters naast 'percentage' ook het aspect 'massaconcentratie', wat bij een rendement niet past, en bevatten AFL_101 en zijn doelparameter een typfout ('influentbelasing'). (definities, bevinding 32)

## `csor:ParameterAspectOmzetting`

- [ ] Redundantie en dubbele betekenis: in alle 20 omzettingen is csor:heeftDoelParameter gelijk aan de parameter van het doel- (en bron-)parameteraspect, dus afleidbaar. csor:conversiefactor betekent hier een factor tussen twee eenheden van verschillende aspecten, op csor:Eenheid een factor ten opzichte van de referentie-eenheid. 19 van de 20 omzettingen zijn omkeerbaar. Vraag: aparte property voor de omzettingsfactor, en heeftDoelParameter schrappen? (definities, bevinding 33)

## `csor:OrganisatieSpecifiekeReferentie`

- [ ] Structuur: alle 8461 referenties verwijzen naar een parameter. dc:type combineert organisatie en soort (bv. VMM_LEGACY_ID, DOV_SYMBOOL) en is daardoor afleidbaar uit dcterms:creator en dc:subject; dc:creator (literal OVO-code) herhaalt dcterms:creator (IRI). skos:prefLabel is de notatie (OSR_14), geen label. De IRI staat onder /id/concept/, maar een referentie is geen skos:Concept en zit in geen conceptschema. (definities, bevinding 34)

## `csor:ParameterTerm`

- [ ] Twee termklassen: csor:ParameterTerm (bronparameter + factor) en csor:VeeltermParameterTerm (bronparameter + factor + verplicht) hebben dezelfde kern. Eén gemeenschappelijke superklasse, of één klasse waarbij 'verplicht' enkel in een veelterm gebruikt wordt, maakt het model eenvoudiger. (definities, bevinding 35)

## `csor:cas`

- [ ] Op de verkeerde klasse: 4 parameters (Koolstof elementair in lucht, in PM10, in PM2.5 en Koolstof totaal in lucht) hebben CAS 7440-44-0, terwijl hun variabele geen CAS heeft. Een CAS-nummer identificeert een stof en hoort op de variabele. (definities, bevinding 37)

## `csor:NatuurkundigeDimensie`

- [ ] Dimensies die geen dimensie zijn (csor_iadopt.md §9.4): ND_22 'mol' is een eenheid (de dimensie is hoeveelheid stof); ND_21 'inwonersequivalent', ND_25 'Effect eenheden' en ND_43 'arbitraire eenheid per volume' zijn rekeneenheden; ND_18 'Geen' staat voor dimensieloos. Koppeling aan qudt:QuantityKind (skos:exactMatch/broadMatch) zou dit zichtbaar maken (csor_iadopt.md §7.3). (definities, bevinding 43)

## `csor:Eenheid`

- [ ] Conversiefactoren en QUDT: 222 van de 360 eenheden hebben geen csor:conversiefactor; 6054 van de 8194 parameteraspecten hebben daardoor minstens een eenheid zonder factor. Een koppeling aan QUDT 3.5.0 via ontleding van het symbool (eenheden/qudt_koppeling.py) levert 213 van de 222 factoren en bevestigt 128 bestaande; daarna blijven 44 parameteraspecten over. Twee factoren zijn fout: E_35 '10*3m³' (0,001 moet 1000 zijn) en E_207 ppb (0,000001 moet 0,0000001 zijn). 168 eenheden dragen een kwalificatie in het symbool (mgN/L, mg/kg ds, ng TEQ/kg): die hoort bij het aspect (referentiestof, referentiebasis), de eenheid is dan de kale QUDT-eenheid; tot dan is skos:broadMatch de juiste koppeling, niet exactMatch. Vast te leggen conventies: jaar = 365,25 d, maand = jaar/12 (QUDT unit:MO is de synodische maand), Nm³ = m³ bij referentiecondities. CSOR heeft geen eigenschap voor een offset (°C, K). (eenheden, bevinding 51)

## `csor:Drager`

- [ ] Dragers (gecorrigeerd na integratie van csor_iadopt.md §5.5 en §9.3): PM10, PM2.5 en TSP zijn geldige matrices (een deeltjesfractie van lucht), net als regen [herzien in bevinding 52: een deeltjesfractie is een beperking op de drager lucht, geen drager]. Niet op zijn plaats: passiveSamplingFilter (DR_4, een staalnametoestel; geen actief parameteraspect gebruikt het). Grensgevallen: bulk depositie en wet-only depositie (matrix neerslag plus staalnamewijze) en materiaal (DR_14, 383 parameters, geen afgebakend medium). Enkel water en biota hebben een skos:definition. (definities, bevinding 29)

## `csor:FractieOfVorm`

- [ ] Een fractie is een beperking, geen variabele of drager (beslist 2026-11-18). Aanleiding: PM10 stond drie keer in het register, als drager (DR_9, 58 parameteraspecten), als variabele (V_1901) en in de codelijst sommatie_stoffen, telkens zonder grenzen; de korrelgrootte stond als 31 variabelen in twee parallelle reeksen, met 10 grenzen dubbel. Gealigneerd met I-ADOPT: de fractie is een iadopt:Constraint; wat ze afbakent (variabele of drager) staat in de deelproperty van csor:heeftSoortWaardebepaling, de grenzen staan als gegevens op de beperking. Gevolg: 66 variabelen worden materiaal + beperking (indeling/deeltjesfracties_splitsing.tsv, 11 materialen); DR_7 TSP, DR_9 PM10 en DR_12 PM2.5 worden een beperking op de drager lucht (201 parameters); de soort waardebepaling wordt 0..n en 'standaard' vervalt. Open: de naam (Beperking), of 'totaal' bij V_584 een tweede beperking is, en de sleutel van de parameter (variabele + drager + verzameling beperkingen). (indeling, bevinding 52)
- [ ] Voorstel, nog geen klasse in het register (open punten I4 en I8). In soortwaardebepaling_rol.csv de categorie 'fractie of vorm': 28 waarden, 465 parameters (telling 2026-10-05).

## `csor:Materiaal`

- [ ] Voorstel, nog geen klasse in het register (bevinding 52, vervangt de deelklasse Deeltjesfractie uit bevinding 49). 66 variabelen, gesplitst in materiaal en beperking in indeling/deeltjesfracties_splitsing.tsv; samen 11 materialen.

## `csor:Testorganisme`

- [ ] Voorstel, nog geen klasse in het register (bevinding 53). 15 variabelen zijn een testorganisme (indeling/iadopt_ContextObject.txt). Een testorganisme heeft nu geen taxonverwijzing (bv. GBIF).

## `csor:heeftContextObject`

- [ ] Testorganisme als variabele (beslist 2026-11-18): P_1353 'Vibrio fisheri EC50 (30m) in water' heeft als variabele het testorganisme V_875 (met tikfout: fischeri; sinds 2007 Aliivibrio fischeri), als soort waardebepaling het eindpunt SWB_31 'EC50 (30m)' en als aspect 'effecteenheid' (KWA_23, eenheid EE, dimensie ND_25, zonder definitie). Een EC50 is een concentratie of verdunning, een effecteenheid vermoedelijk een toxische eenheid (TU = 100/EC50): label en eenheid spreken elkaar tegen. Dezelfde toets staat onder drie variabelen en vier parameters met drie modelleringen: V_875 (P_1353 EC50, P_1352 LC50: een LC50 past niet bij een luminescentieremmingstoets, nakijken), V_1236 'Vibrio Fischeri' (P_1782 en P_2031, de toets en de voorbehandeling 'na Zahn Wellens' als soort waardebepaling, aspect 'percentage effect') en V_927 'Microtox Solid Phase' (bodem). Na herschikking: variabele water (het staal), aspect EC50 na 30 min, toxische eenheden of % remming, contextobject Aliivibrio fischeri, procedure ISO 11348 bij de observatie, 'na Zahn Wellens' als voorbehandeling (beperking). 15 testorganismen en 28 parameteraspecten zijn betrokken. (indeling, bevinding 53)

## `csor:Organisme`

- [ ] Voorstel, nog geen klasse in het register (open punten I2 en I8). In variabele_rol.csv de rol 'organisme (studieobject)': 34 variabelen. Een organisme heeft nu geen taxonverwijzing (bv. GBIF, NCBI Taxonomy). Zie open vraag 48.

## `csor:Stof`

- [ ] Voorstel, nog geen klasse in het register (csor_iadopt.md open punten I2 en I8). In variabele_rol.csv de rol 'stof': 1224 variabelen (telling 2026-10-05). Zie open vraag 48.

## `csor:Stofgroep`

- [ ] Voorstel, nog geen klasse in het register (open punten I2 en I8). In variabele_rol.csv de rol 'stofgroep': 394 variabelen. Zie open vraag 48.
