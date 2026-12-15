# Changelog — csor.ttl en csor-criteria.ttl

Elke wijziging aan een definitie of criterium komt hier, met datum en reden. De volgende run
van de pipeline toont in `output/verschil.csv` welke elementen daardoor verschuiven.

## 0.7 — 2026-12-14
- `csor.ttl`: het parameteraspect is de geobserveerde eigenschap uit SOSA
  (`rdfs:subClassOf sosa:ObservableProperty`, prefix sosa toegevoegd); wat bij de procedure hoort,
  zit er enkel in als afkooksel via de soort waardebepaling (beslist 2026-12-14).
- `csor.ttl`: een referentiebasis (droge stof, nat gewicht) is een soort waardebepaling op de
  drager, het afkooksel van de voorbehandeling (beslist 2026-12-14). Opgenomen in de definitie van
  `csor:FractieOfVorm`, het voorbeeld van `csor:SoortWaardebepaling` en de scopeNote van
  `csor:KwantificeerbaarAspect`. Dit draait de eerdere verhuizing van de basis naar de aspecten
  terug (zie documents/REVIEW.md §2).
- `csor-criteria.ttl`: nieuw hard criterium aspect-referentiebasis: 17 aspecten met 'droge stof' of
  'nat gewicht' in het label → Opsplitsen (KWA_109–120, 126, 134, 135, 145, 147). Gevolg na s06:
  1907 parameteraspecten herschikken (was 546).

- `csor.ttl`: voorbeeld bij `csor:Materiaal`: V_2115 Droge stof (beslist 2026-12-14), met de
  twee rollen van 'droge stof' (variabele tegenover referentiebasis). `beslissingen.csv` en
  `ijkset.csv`: V_2115 → Materiaal.

- `csor.ttl`: water als variabele is de stof H2O (voorbeeld bij `csor:Stof`); de drager water is
  het medium, niet de stof (scopeNote `csor:Drager`). `beslissingen.csv` en `ijkset.csv`: V_2216
  Vochtgehalte → Opsplitsen (water + massaverhouding).

- `csor.ttl`: eigenschap van het medium (beslist 2026-12-14): bij temperatuur van water is water
  de variabele en de drager; de drager is redundant maar blijft (temperatuur van water in het vaste
  deel van de aarde). De uitspraken dat de drager dan het ObjectOfInterest is, zijn vervangen
  (Variabele, Drager, heeftDrager, Fenomeen, kopcommentaar; scopeNote srt:Opsplitsen).
  `beslissingen.csv`: V_785 Temperatuur → KwantificeerbaarAspect.
- Herstel: de herschrijving van `csor:SoortWaardebepaling` in 0.6 was door een te ruim zoekpatroon
  in het blok van `csor:Variabele` beland (definitie, scopeNote en voorbeelden van Variabele
  overschreven, die van SoortWaardebepaling ongewijzigd). Variabele hersteld uit git HEAD, de
  nieuwe tekst naar SoortWaardebepaling verplaatst; drie leestekenfouten ('.;') hersteld.

- pH (beslist 2026-12-14): voorstel KWA_149 'pH' (dimensie en eenheid 'Geen'), correctie V_1750
  'Zuurtegraad' → 'Waterstofion'; voorbeeld bij `csor:Stof`. `beslissingen.csv`: V_1750 Stof,
  V_786 aspect, V_310 en V_705 opsplitsen. Omhangen en samenvoegen van parameters nog open.

- Twee grootheden in één parameteraspect zijn onmogelijk (beslist 2026-12-14, aanleiding PAS_7181
  'pH (standaard in water): massaconcentratie'): scopeNote `csor:ParameterAspect`, regel in
  `s06_doorrekenen.py` (variabele is zelf een grootheid + ander aspect → verwijderen). 7 treffers.

- De oorzaak wegnemen, niet alleen de gevolgen (2026-12-14): `voorstellen/correcties.ru` hangt de
  pH-parameters om naar V_1750 waterstofion met aspect KWA_149, en P_1200 Temperatuur in water naar
  de stof water (V_2244, nieuw voorstel in `voorstellen/variabele.ttl`). `beslissingen.csv` kreeg
  een optionele kolom `doelconcept` (V_785 → KWA_13, V_786 → KWA_149) en zes PAS als Verwijderen.
  s06 overschrijft een element met een eigen beslissing (verwijderen, misplaatst) niet meer.

- P_3910 'Zuurtegraad in water' samengevoegd in P_1204 'pH in water' (beslist 2026-12-14): verouderd
  met dcterms:isReplacedBy, net als PAS_5330 (→ PAS_2117), volgens de gewoonte van het register.

- Temperatuur van bodem en lucht (beslist 2026-12-14): voorstellen V_2245 'Vaste deel van de aarde'
  en V_2246 'Lucht' (Materiaal); P_1201 en P_3069 hangen erheen. V_785 heeft geen gebruik meer.

- Twee variabelen water (beslist 2026-12-14): zuiver water V_2244 (Stof, H2O) en water als medium
  V_2247 (Materiaal), plus regen V_2248; het medium is de variabele bij eigenschappen van het medium.
  P_1200 gaat naar V_2247; de geleidbaarheidsparameters (V_860) naar het medium. Drager-scopeNote,
  Stof- en Materiaalvoorbeelden aangepast.

## 0.9 — 2026-12-15
- `csor.ttl`: depositie (keuze b, gebruiker). Wet-only depositie (DR_13) en bulk depositie (DR_10)
  zijn geen dragers: de collector is de procedure, het opgevangen deel het afkooksel. Nieuw (voorstel):
  drager DR_15 atmosferische depositie, soorten waardebepaling SWB_93 nat en SWB_94 nat + droog
  (FractieOfVorm). Drager-scopeNote en FractieOfVorm-voorbeeld aangepast; de onbesliste zin
  'materiaal (DR_14) is geen afgebakend medium' is vervangen door 'open'.
- `voorstellen/correcties.ru`: de 177 parameters met DR_13 of DR_10 krijgen DR_15 en SWB_93 of SWB_94
  (SWB_1 standaard vervangen, een andere soort waardebepaling blijft ernaast); de labels van hun
  parameteraspecten volgen ('(nat in atmosferische depositie)'). Parameterlabels nog niet aangepast.
- Regen (keuze b, gebruiker): regen (DR_11) is natte atmosferische depositie; de soort neerslag is
  een kenmerk van het staal (zoals oppervlaktewater bij water), geen drager op de parameter
  (een hiërarchie voor het staal is open voor het team). `csor.ttl`: zin in de scopeNote van `csor:Drager`. Correcties: 21
  parameters in regen vallen samen met een parameter in wet-only depositie en worden verouderd
  (`dcterms:isReplacedBy`); 22 dubbele parameteraspecten idem; 24 andere parameteraspecten verhuizen
  naar de wet-only-parameter; alle 67 regenparameters krijgen DR_15 + SWB_93.
- DR_11 regen naar Review (gebruiker): of de dragers een hiërarchie krijgen (regen als smallere drager
  voor het staal, `skos:broader` DR_15) beslist het team; zie OPEN_VRAGEN.md. De regenbeslissing zelf
  blijft. `csor.ttl`: regen niet langer als voorbeeld van een drager (definitie Drager, scopeNote
  Fenomeen).
- s04: nieuwe ijkstatus 'verouderd' als zonder modellen geen enkel oordeel met de huidige prompt in
  de cache staat (de definities zijn gewijzigd). Vroeger gaf dat 'gezakt' en ging alle modeluitvoer
  naar review. s05 gebruikt dan de consensus van de vorige modelrun, gemarkeerd als verouderd.
- Gevolg na s06 (zonder modellen): whitelist 10614 → 11098, herschikken 2453 → 2371, review 2084 →
  1684. De wijziging aan `csor.ttl` verandert alle prompts: de volgende modelrun beoordeelt alle 904
  elementen opnieuw (~3,5 u).

## 0.8 — 2026-12-14

- 2026-12-15: V_49 'Koolwaterstoffen, totaal' blijft voorlopig een variabele (Stofgroep, gebruiker). De
  opsplitsing (V_2249 Koolwaterstoffen + SWB_3 totaal) is teruggedraaid; zie OPEN_VRAGEN.md.
- `voorstellen/correcties.ru`: PAS_4463 (P_2706, wet-only depositie): aspect KWA_15 'geen' → KWA_149 pH,
  label '…: pH' (gebruiker).
- `beslissingen.csv`: nieuwe uitkomst Review (bewust open; wint van criteria en modellen, status
  review). DR_14 'materiaal' → Review (gebruiker), in plaats van het modeloordeel Verwijderen.
  Gevolg na s06: herschikken 3153 → 2453, review 1383 → 2084. Zie OPEN_VRAGEN.md bij `csor:Drager`.
- Pipeline: kolom `correctie` in `status.csv`, `misplaatst.csv`, `review.csv`, `verwijderen.csv`
  en de whitelists. Ze noemt het blok uit `voorstellen/correcties.ru` dat het element wijzigde,
  of `via <rol> <notatie>` voor een gecorrigeerde koppeling. Aanleiding: P_3179 'pH in regen' stond
  op de whitelist, terwijl het register nog V_786 als variabele heeft; het klopt pas na de
  pH-correctie (V_786 → V_1750). s07 publiceert daarom de gecorrigeerde graph. Run 2026-12-14:
  26 elementen op de whitelist met correctie, statussen ongewijzigd.
- Model: Qwen4-35B-A3B (unsloth UD-Q4_K_M, 35 GB; Q6_K past niet in 48 GB) vervangt Qwen3.8 27B in
  de sorteerrun (`config.yml`). Proef: 3,9 s/element tegen 12 s voor Qwen3.8.
- SWB_12 'na Zahn Wellens' → FractieOfVorm (beslist 2026-12-14): een toets die tegelijk procedure en
  afkooksel is, is binnen het CSOR een soort waardebepaling (scopeNote srt:Procedure, voorbeeld
  bij FractieOfVorm, dat er nog geen had).
- Samengestelde soorten waardebepaling mogen samen blijven (beslist 2026-12-14): SWB_11 → FractieOfVorm;
  scopeNote srt:Opsplitsen en definitie csor:heeftSoortWaardebepaling.
- SWB_1 'standaard' blijft (beslist 2026-12-14): Parameter krijgt minCardinality 1 op
  heeftSoortWaardebepaling; 'standaard' staat nooit naast een andere (SoortWaardebepaling,
  heeftSoortWaardebepaling, srt:GeenBeperking aangepast).
- Nieuwe klasse `csor:Referentievoorwaarde` (soort waardebepaling: herleid naar 25°C, normaalcondities),
  disjunct met FractieOfVorm en Statistiek; toegelaten in de codelijst soortwaardebepaling.
- `csor:heeftSoortWaardebepaling`: definitie volgt het afkooksel-principe; meerdere per parameter
  mag (beslist 2026-12-14). Voorstel SWB_92 'herleid naar 25°C'; correcties op P_1317, P_1318,
  P_2646 (in plaats van SWB_1) en P_2025 (naast SWB_12), labels PAS_2305, 2306, 4366.
- QUDT nagekeken: quantitykind:ElectrolyticConductivity past bij KWA_14; geen grootheid met een
  referentietemperatuur.

## 0.6 — 2026-12-14
- Werkwijze (beslist 2026-12-14): vertrek van het parameteraspect en ontleed het; van daaruit
  blijkt welk onderdeel een element is. Vastgelegd in de scopeNote van `csor:ParameterAspect`
  (die ook de oude uitsluiting van statistiek corrigeert) en in de systeemprompt. s03 toont de
  modellen nu bij elk element tot 5 parameteraspecten waarin het voorkomt, ontleed in variabele,
  drager, soort waardebepaling en aspect.
- `csor-criteria.ttl`: `srt:Opsplitsen` dekt 'twee of meer' onderdelen; voorbeeld V_1801
  Deeltjesaantal 10-20 nm (deeltjes + aantal + fractie). `beslissingen.csv`: de 12
  deeltjesaantallen → Opsplitsen.
- `csor.ttl`: definitie van `csor:SoortWaardebepaling` herschreven vanuit het afkooksel-principe
  (beslist 2026-12-14): een soort waardebepaling is het benoemde afkooksel van een procedure, het
  deel dat verandert wat de waarde betekent. Twee soorten: `csor:FractieOfVorm` (beperking) en de
  nieuwe klasse `csor:Statistiek` (afkooksel van de aggregatiestap; iadopt:StatisticalModifier).
  De volledige procedure blijft bij de observatie (sosa:usedProcedure). scopeNote: statistieken
  staan niet meer bij 'niet op zijn plaats'; voorbehandelingen noemen de procedure, het afkooksel
  is de fractie. De voorgestelde hernoeming naar 'Beperking' vervalt: de klasse omvat nu meer dan
  beperkingen.
- `csor-criteria.ttl`: bestemming `srt:Statistiek` (buiten CSOR) vervangen door `csor:Statistiek`,
  toegelaten in de codelijst soort waardebepaling. Criterium swb-statistiek beslist nu dat een
  statistiek in die codelijst op zijn plaats is (SWB_40 standaard deviatie → whitelist); regex
  uitgebreid met mediaan, maximaal, minimaal. `srt:Procedure` kreeg een scopeNote die het
  afkooksel uitsluit.

## 0.5 — 2026-12-14
- `csor.ttl`: scopeNote bij `csor:Stof`: een InChI kan meer of minder specifiek zijn. Een InChIKey
  zonder stereolaag (middenblok UHFFFAOYSA) is één stof met open stereochemie; de stereo-isomeren
  zijn specifiekere stoffen eronder (skos:broader). Constitutie-isomeren samen blijven een stofgroep.
- `csor.ttl`: V_2 Hexachloorcyclohexaan van voorbeeld bij `csor:Stofgroep` naar voorbeeld bij
  `csor:Stof`; nieuwe scopeNote bij `csor:Stofgroep` sluit stereo-isomeren van één verbinding uit.
  Aanleiding: het InChIKey-criterium besliste Stof, het voorbeeld zei Stofgroep. Het criterium
  klopt (PubChem CID 727).
- `ijkset.csv`: V_2 verwacht Stof (beslist, gecontroleerd).
- `csor.ttl`: rdfs:comment van `csor:eea` herschreven. De eigenschap bevat twee codesystemen
  (120 EC-nummers, 41 EEA WISE ObservedProperty-codes, 5 onbekend), zonder prefix en dus
  dubbelzinnig (V_16: EEA_32-23-5 tegenover CAS_32-23-5). De vorige toelichting ('vaak het
  EC/EINECS-nummer') was te stellig. Geen invloed op de vragen aan de modellen.
- `csor-criteria.ttl`: scopeNote van `srt:Opsplitsen` dekt nu een grootheid met een statistiek of
  begrenzing in het label (V_1946 Maximale Temperatuur = temperatuur + maximaal); voorheen ging
  Statistiek voor. Een element dat enkel een statistiek is (SWB_40) blijft Statistiek. Voorbeelden
  bij `srt:Statistiek` en `srt:Opsplitsen` aangepast.
- `beslissingen.csv`: V_1946 → Opsplitsen (beslist); V_1947 Minimale Temperatuur naar analogie.
- `ijkset.csv`: V_1946 verwacht Opsplitsen (beslist, gecontroleerd).
- Nieuwe map `bronnen/` met de EEA WISE-lijst ObservedProperty (1021 codes) en
  `pipeline/haal_eea.py` om ze op te halen. Eionet gaf op 2026-12-14 HTTP 503; de lijst is daarom
  voorlopig overgenomen uit `csor-testing/data/source/` (ophaaldatum onbekend, zie `.meta.json`).
  Opnieuw ophalen met `pipeline/haal_eea.py` zodra Eionet bereikbaar is.

## 0.4 — 2026-12-11
- `csor-criteria.ttl`: nieuwe bestemming `srt:Opsplitsen` voor elementen die in één label twee
  onderdelen samenvoegen (Windrichting = wind + richting). Kandidaat in de taalkundige stap.
  Aanleiding: de modellen waren het oneens over Windrichting en Windsnelheid, omdat geen klasse
  'samengesteld' uitdrukte.
- `csor.ttl`: scopeNote van `csor:Fenomeen` verwijst naar `srt:Opsplitsen`.
- Prompt (`pipeline/prompts/taalkundig_systeem.md`): regel over grootheden in het label aangepast
  (enkel grootheid → aspect; ding of fenomeen + grootheid → Opsplitsen).

## Voorstellen aan het register — 2026-12-11
- Nieuwe map `voorstellen/`: voorgestelde concepten (`*.ttl`, vorm zoals in het register, met
  `srt:status "voorstel"`) en correcties op bestaande elementen (`correcties.ru`, SPARQL Update).
  s01 laadt ze na het register, stopt als een voorgestelde URI of notatie al bestaat, en
  `elementen.csv` krijgt de kolom `herkomst` (register/voorstel).
- KWA_148 'snelheid' (dimensie ND_20, eenheid E_214 m/s) voorgesteld; PAS_4424 en PAS_5109
  (Windsnelheid vectorieel en scalair) van KWA_22 'neerslag' naar KWA_148.
- E_214 m/s geschrapt als toepasbare eenheid van KWA_22 'neerslag' (kwam van windsnelheid).

## 0.3 — 2026-12-11
- `csor.ttl`: nieuwe deelklasse `csor:Fenomeen` van `csor:Variabele` (wind, neerslag), disjunct
  met Stof, Stofgroep, Organisme en Materiaal. De definitie en scopeNote van `csor:Variabele` zijn
  aangepast: Windrichting en Windsnelheid zijn niet langer een eigenschap-als-variabele, maar een
  fenomeen (wind) met de grootheid in het label. Aanleiding: review van de analysedocumenten
  (`documents/REVIEW.md` §3.3). Het Domein-document noemde windrichting een observatiekenmerk.
- `csor-criteria.ttl`: `csor:Fenomeen` is toegelaten in de codelijst variabele en is een kandidaat
  in de taalkundige stap.

## 0.2 — 2026-12-11
- `srt:stof-cas` van hard naar signaal, en enkel nog voor variabelen zonder InChIKey. Reden: een
  CAS-nummer identificeert ook mineralen, UVCB's en micro-organismen. In het register beslisten
  het nummer alleen 51 variabelen, waaronder V_1357 '= PFOStotaal - PFOS' (een afleiding) en V_2243
  'testvariabele ZS' (te verwijderen). Die 51 gaan nu naar de taalkundige stap.

## 0.1 — 2026-12-11
- `csor.ttl`: klassen, properties, restricties en definities overgenomen uit
  `csor-testing/model_herwerking/ontologie/csor-model.ttl` (2026-11-18), zonder open modelvragen en
  zonder verwijzingen naar bevindingen.
- `csor-criteria.ttl`: eerste versie. Bestemmingen buiten CSOR, toegelaten klassen per codelijst,
  17 criteria: 12 hard, 4 standaard, 1 signaal (vanaf 0.2: 11 hard, 2 signaal).
- `OPEN_VRAGEN.md`: de 58 open modelvragen (29 termen) uit de editorialNotes van csor-model.ttl.
- Overgang: `standaard` (SWB_1) blijft toegelaten in de soort waardebepaling (`srt:GeenBeperking`).
