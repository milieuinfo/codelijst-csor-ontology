# Review van de oorspronkelijke analysedocumenten

Datum: 2026-12-11.

Getoetste documenten:
- *Conceptuele definities CSO Register parameters-2.pdf*
- *Domein_ Parameters & variabelen*
- *CSOR Informatiemodel*

Ze zijn getoetst aan:
- het register: de gepinde commits uit `config.yml`, samen 15.337 elementen;
- de ontologie `csor.ttl`, versie 0.1.

## 1. Wat het register bevestigt

| Bewering in de documenten | Register |
|---|---|
| Parameter = variabele + soort waardebepaling + drager | Klopt. Elke parameter heeft precies 1 soort waardebepaling. |
| Afleiding via veelterm, verhouding of RWZI-rendement | Klopt: 131 / 4 / 5. Geen doelparameter heeft meer dan één type, en elke veelterm heeft termen. |
| Type kwantificeerbaar aspect: individuele observatie, vracht | Klopt: 117 en 22. |
| Variabeletypes: chemisch agens, fysische eigenschap, bio-indicator, groep | Klopt. Het register heeft 4 `skos:Collection`s: 1242 / 142 / 72 / 443. Elke variabele zit in precies 1 collection. |
| Eenheid = basiseenheid × factor | Klopt in de praktijk. 189 eenheden hebben een `skos:broader` naar een basiseenheid. |
| Waardebepaling omvat analysemethode en afleiding (Domein) | In lijn met `csor.ttl`: methodes gaan naar `sosa:Procedure`, afleidingen worden apart gemodelleerd. |

## 2. Verouderd, of het register ziet er anders uit

- **Type soort waardebepaling (totaal / per droge stof / per nat gewicht).**
  - Geen enkele soort waardebepaling vermeldt "droge stof" of "nat gewicht".
  - Dat zit nu in de kwantificeerbare aspecten, bv. "massaverhouding per nat gewicht" en "massa
    equivalent PFOA per massa droge stof".
  - De eenheidalias die daaraan gekoppeld is (gN/kg) bestaat dus ook niet meer.
- **"Aggregatie" als type kwantificeerbaar aspect.**
  - Dit type komt niet voor in het register.
  - Statistieken (gemiddelde, percentiel, maximum, ...) staan in het register als soort
    waardebepaling. Het criterium `swb-statistiek` vangt ze op.
- **Resultaattype.** Dit hangt in het register aan het aspect (139 kwantificeerbare + 3
  kwalificeerbare), niet aan de parameter.
- **Parameteraspect verwijst naar een kwantificeerbaar aspect.**
  - Het register bevat ook kwalificeerbare aspecten (3).
  - Een classificatielijst bij een kwalificeerbaar aspect ontbreekt volledig (0).
- **Externe ID CAS/EEA.**
  - De InChIKey (1234 variabelen) staat niet in het informatiemodel. Het sterkste
    deterministische criterium ontbreekt dus in de "permanente documentatie".
  - 4 *parameters* hebben een `csor:cas`, terwijl CAS volgens het model bij de variabele hoort.
- **Variabelesubtypes BiotischeIndex en HydromorfologischeIndex** (Domein-diagram). Deze bestaan
  niet als type in het register. Daar zijn het enkel de vier collections.
- **Niet in het RDF-register** (eventueel enkel in de applicatie, niet geverifieerd):
  - Domein, Matrix en Eenheidalias;
  - het type soort waardebepaling en de vlag "standaard" bij kwantificeerbare aspecten;
  - parameterconfiguratie, rapporteringscontext, drempelwaarde en rapportpakket.

## 3. Waar de documenten `csor.ttl` tegenspreken (beslissing nodig)

1. **Variabele = "kenmerk", inclusief fysische eigenschappen.**
   - In `csor.ttl` is een variabele een *ding*: een stof, stofgroep, organisme of materiaal.
     Eigenschappen zijn daar aspecten.
   - Het register volgt de documenten: 142 fysische eigenschappen.
   - De documenten twijfelden zelf al: Salmonella, Straling, Luchtdruk en pH zijn in het
     Domein-document met "(??)" gemarkeerd.
2. **Soort waardebepaling = "de manier (of groep van compatibele manieren) waarop een waarde wordt
   toegekend".**
   - `csor.ttl` definieert een soort waardebepaling als een *beperking* (fractie of vorm).
     Methodes horen daar bij `sosa:Procedure`.
   - Volgt men het document, dan zijn GC-MS en "berekening" correct als soort waardebepaling. De
     criteria `swb-analysemethode` en `swb-project` zijn dan te streng.
3. **Observatiekenmerk** (Domein): gewicht, volume, diepte en windrichting zijn *geen* variabelen.
   - Hier heeft het document gelijk en wijkt het register af. Deze elementen staan nog als
     variabele in het register:

     | Variabele | Label |
     |---|---|
     | V_202 | Gewicht |
     | V_703 | Volume |
     | V_52 | Bemonsteringsdiepte |
     | V_1709 | Windrichting (*) |
     | V_1957, V_1739 | Windsnelheid (*) |

     (*) Later voorstel: dit zijn geen observatiekenmerken, maar een combinatie van variabele 'wind' en
     aspect 'richting' of 'snelheid'. In het register heeft Windrichting al het aspect 'hoek'. Windsnelheid
     heeft ten onrechte het aspect 'neerslag'. Zie `OPEN_VRAGEN.md` onder `csor:Variabele`.

   - `csor.ttl` heeft hier nog geen bestemming voor: er is geen klasse of criterium
     "Observatiekenmerk".
4. **Drager = medium.**
   - Dit klopt met `csor.ttl`.
   - Het register wijkt af:
     - PM10, PM2.5 en TSP zijn een fractie;
     - `passiveSamplingFilter` is een toestel;
     - "materiaal" is geen medium.
   - Deze elementen worden al als misplaatst gemarkeerd.
5. De typo "obeservatie" staat nog in de definitie van het conceptschema in het register.

## Conclusie

Het informatiemodel noemt zichzelf "permanente documentatie", maar is op deze punten niet meer
up-to-date:
- het type soort waardebepaling;
- de eenheidalias;
- de aggregatie;
- de InChIKey;
- het resultaattype bij het aspect.

Inhoudelijk ligt de echte keuze bij de punten 3.1 en 3.2. Daar beschrijven de documenten de
bestaande praktijk, terwijl `csor.ttl` bewust een strengere lijn kiest. Punt 3.3 vraagt een
nieuwe bestemming in `csor-criteria.ttl`.
