# Het model

CSOR splitst een observatie in onafhankelijke dimensies. Elke klasse beantwoordt één vraag, en
een begrip hoort in precies één dimensie.

| Vraag | Klasse | Wat | I-ADOPT |
|---|---|---|---|
| **Wat** | [Variabele](klassen/Variabele.md) | het bestanddeel: stof, stofgroep, organisme(groep), materiaal, fenomeen | ObjectOfInterest |
| **Waarin** | [Drager](klassen/Drager.md) | het medium, de matrix | Matrix |
| **Welk deel** | [SoortWaardebepaling](klassen/SoortWaardebepaling.md) | fractie of vorm, statistiek, referentievoorwaarde | Constraint / StatisticalModifier |
| **Grootheid** | [KwantificeerbaarAspect](klassen/KwantificeerbaarAspect.md) / [KwalificeerbaarAspect](klassen/KwalificeerbaarAspect.md) | wat de waarde voorstelt | Property |

Eenheid, analysemethode, staalnametoestel en project horen in de observatie (het resultaat,
`sosa:usedProcedure`, `sosa:Sampler`, provenance), niet in de eigenschap.

## Samenstelling

```mermaid
flowchart LR
    V[Variabele<br/><i>wat</i>] --> P
    D[Drager<br/><i>waarin</i>] --> P
    S[SoortWaardebepaling<br/><i>welk deel</i>] --> P
    P[Parameter] --> PA
    A[Kwantificeerbaar- of<br/>KwalificeerbaarAspect<br/><i>grootheid</i>] --> PA
    PA[ParameterAspect<br/>= sosa:observedProperty<br/>= iadopt:Variable]
    A -.-> ND[NatuurkundigeDimensie]
    A -.-> E[Eenheid]
    ND -.-> E
```

- **Parameter** = Variabele × Drager × SoortWaardebepaling. Elke combinatie komt hoogstens één
  keer voor. Een parameter mist de grootheid en is dus nog geen observeerbare eigenschap.
- **ParameterAspect** = Parameter × Aspect. Elke combinatie komt hoogstens één keer voor. Het
  parameteraspect is wat een observatie observeert (`sosa:observedProperty`), en het enige
  CSOR-niveau dat aan de definitie van `iadopt:Variable` voldoet.

## Rol bepaalt de dimensie

Een kenmerk zoals temperatuur of debiet is een grootheid en geen variabele. De variabele is dan
het ding zelf: water bij temperatuur van water. Of iets variabele of drager is, hangt af van
zijn rol. Water is drager bij *DDT in water*, en kan bestanddeel zijn van de bodem.

## Afleidingen en omzettingen

Naast de codelijstklassen kent het model rekenregels tussen parameters:

| Klasse | Rekenregel |
|---|---|
| [ParameterAfleidingVeelterm](klassen/ParameterAfleidingVeelterm.md) | som van bronparameters × factor ([VeeltermParameterTerm](klassen/VeeltermParameterTerm.md)) |
| [ParameterAfleidingVerhouding](klassen/ParameterAfleidingVerhouding.md) | teller / noemer ([ParameterTerm](klassen/ParameterTerm.md)) |
| [ParameterAfleidingRWZIRendement](klassen/ParameterAfleidingRWZIRendement.md) | zuiveringsrendement van één bronparameter |
| [ParameterAspectOmzetting](klassen/ParameterAspectOmzetting.md) | omrekening tussen twee parameteraspecten van dezelfde parameter |

[OrganisatieSpecifiekeReferentie](klassen/OrganisatieSpecifiekeReferentie.md) vertaalt tussen
de code van een organisatie en een CSOR-parameter.

## Opbouw van een definitie

Elke klasse en eigenschap heeft dezelfde tekstvelden:

| Veld | Inhoud |
|---|---|
| `skos:definition` | wat het is (genus) en wat het onderscheidt van de andere klassen; **normatief** |
| `skos:scopeNote` | wat er niet onder valt, met concrete voorbeelden uit het register |
| `skos:example` | typische instanties |
| `rdfs:comment` | beschrijving van de huidige praktijk (niet normatief) |
