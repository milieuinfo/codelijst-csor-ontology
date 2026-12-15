# codelijst-csor-ontology

De CSOR-ontologie en een herhaalbare pipeline die elk element van de CSOR-codelijsten toetst aan
de definities in die ontologie.

- **Whitelist**: elementen die op hun plaats staan, en dus gepubliceerd mogen worden.
- **Misplaatst**: elementen die in een andere klasse thuishoren, met de plaats waar ze
  thuishoren. Bijvoorbeeld de variabele Temperatuur, die een kwantificeerbaar aspect is.
- **Review**: elementen waarover nog geen betrouwbaar oordeel bestaat.

De ontologie wordt iteratief verfijnd. Een scherpere definitie verandert de toetsing, en de
volgende run toont wat er verschuift.

## Snel starten

```bash
/usr/bin/python3 -m venv .venv
.venv/bin/pip install --index-url https://pypi.org/simple -r requirements.txt
.venv/bin/python pipeline/run.py --zonder-modellen   # alleen de deterministische stappen
.venv/bin/python pipeline/run.py                     # met de lokale modellen (llama-swap)
.venv/bin/python pipeline/s03_taalkundig.py --element V_785 --limiet 5   # s03 testen op een deel
```

### De taalkundige stap (s03)

- **Modellen** (`config.yml`, `llm.modellen`): `qwen4-35b-a3b-direct` (Qwen4-35B-A3B, unsloth
  UD-Q4_K_M; sinds 2026-12-14, vervangt `qwen3.8-27b-direct`) en `muse-glimmer-30b-direct`,
  de varianten zonder redeneerfase in llama-swap (`~/.config/llama-swap/config.yaml`).
- **Prompt**: `pipeline/prompts/taalkundig_systeem.md` + de definitie, toelichting en voorbeelden
  van elke kandidaatklasse uit `csor.ttl`; daarna het element met zijn eigenschappen, zijn gebruik
  in het register en de signalen uit s02.
- **Route**: `/upstream/<model>/apply-template` en `/upstream/<model>/completion` met een
  JSON-schema, niet `/v1/chat/completions`: bij Muse Glimmer past llama.cpp de grammatica daar niet
  toe en blijft het antwoord leeg.
- **Cache**: `cache/llm/<model>/`, sleutel = hash van het volledige verzoek. Een gewijzigde definitie
  of prompt leidt tot een nieuwe beoordeling van precies de betrokken elementen; een onderbroken
  run hervat vanzelf. Een deelrun (`--element`, `--limiet`, `--schema`) overschrijft de
  `llm_*.csv`-bestanden met enkel dat deel.
- **Duur**: ongeveer 15–20 s per element per model; een volledige run (± 900 elementen, twee
  modellen) duurt zo'n 8 uur, een herhaling uit de cache enkele seconden.
- **Consensus**: beide modellen dezelfde klasse en geen van beide 'laag'.

### De ijking (s04) en `ijkset.csv`

- `ijkset.csv` bevat per element de klasse waar het volgens de ontologie thuishoort (`verwacht`),
  met de herkomst daarvan (ontologie, criterium, beslissing, voorstel) en of een mens dat
  nagekeken heeft (`gecontroleerd` ja/nee). Duidelijke én lastige gevallen; echte twijfelgevallen
  zonder afgesproken antwoord horen er niet in.
- s04 laat elk element van de ijkset beoordelen met exact de prompt van s03 (ook elementen die s02
  al beslist heeft) en meet per model de juistheid, en voor de consensus de dekking en de precisie
  (aandeel juist binnen de consensus).
- Drempel (`config.yml`, `ijking`), enkel op de gecontroleerde regels:

  | Status | Voorwaarde | Gevolg in s05 |
  |---|---|---|
  | onvoldoende | minder dan `min_gecontroleerd` gecontroleerde regels | consensus telt, bron `modellen (niet geijkt)` |
  | geslaagd | precisie ≥ `min_overeenstemming_consensus` | consensus telt, bron `modellen` |
  | gezakt | precisie lager | alle modeloordelen naar review |

- Uitvoer: `output/ijking.csv`, `output/ijking_verwarring.csv`, `output/tussen/ijking.json`.
- `run.py --zonder-modellen` draait s04 enkel uit de cache (geen modelaanroepen): zo herreken je de
  ijking meteen nadat je `ijkset.csv` nagekeken hebt.

## Opbouw

| Pad | Inhoud |
|---|---|
| `src/main/resources/.../ns/csor/csor.ttl` | de ontologie: klassen met `skos:definition`, `skos:scopeNote`, `skos:example` |
| `src/main/resources/.../ns/csor/csor-criteria.ttl` | bestemmingen buiten CSOR, toegelaten klassen per codelijst, deterministische criteria (SPARQL) |
| `config.yml` | bron-repo's met **vastgepinde commits**, LLM-endpoint en modellen, drempels |
| `beslissingen.csv` | manueel beslissingsregister: wint altijd |
| `bronnen/` | externe referentielijsten met herkomst (`*.meta.json`: URL, ophaaldatum, sha256). Nu: EEA WISE ObservedProperty (`pipeline/haal_eea.py`), om `csor:eea`-codes te duiden |
| `voorstellen/` | voorgestelde nieuwe concepten (`*.ttl`) en correcties op bestaande elementen (`correcties.ru`), nog niet in het register |
| `OPEN_VRAGEN.md` | open modelvragen (nog niet beslist, dus niet in `csor.ttl`) |
| `CHANGELOG.md` | wijzigingen aan definities en criteria |
| `pipeline/` | de stappen s01–s08 en `run.py` |
| `output/` | resultaten (gecommit); `output/tussen/` is gitignored |

## Stappen

| Stap | Wat | Model nodig |
|---|---|---|
| s01 bron | het volledige register lezen van de vastgepinde commits (`git show`) | nee |
| s02 criteria | de SPARQL-criteria uit `csor-criteria.ttl` toepassen | nee |
| s03 taalkundig | onbesliste elementen laten beoordelen door twee lokale modellen, met een prompt die uit de definities wordt opgebouwd | ja |
| s04 ijking | de modellen toetsen aan `ijkset.csv`; bepaalt of hun consensus telt | ja (of enkel cache) |
| s05 samenvoegen | beslissing > criterium > consensus > review; status per element | nee |
| s06 doorrekenen | parameters en parameteraspecten volgen hun componenten (SPARQL) | nee |
| s07 publiceren | gefilterde SKOS naar de codelijst-repo's (working tree, geen commit); publiceert de gecorrigeerde graph (register + `voorstellen/`), want elementen met een `correctie` kloppen pas na die correctie | nee |
| s08 verschil | wat is verschoven sinds de vorige run, en waarom | nee |

## Statussen

| Status | Betekenis |
|---|---|
| `whitelist` | de doelklasse hoort bij de huidige codelijst |
| `misplaatst` | de doelklasse hoort elders; `doelcodelijst` zegt waar, of `buiten CSOR` |
| `herschikken` | een parameter of parameteraspect die zelf juist is, maar verwijst naar een concept dat verhuist |
| `review` | geen betrouwbaar oordeel: conflict, modellen oneens of onzeker, nog niet beoordeeld |
| `verwijderen` | benoemt niets dat in het model een plaats heeft |

## Iteratielus

1. Scherp een definitie of scopeNote aan in `csor.ttl`, of voeg een criterium toe in
   `csor-criteria.ttl`. Noteer de wijziging in `CHANGELOG.md`.
2. Draai `pipeline/run.py`. Alleen elementen waarvan de prompt verandert, worden opnieuw door de
   modellen beoordeeld; de rest komt uit de cache.
3. Bekijk `output/verschil.csv` en `output/review.csv`.
4. Leg beslissingen over elementen vast in `beslissingen.csv`. Een beslissing over het model
   verwerk je in `csor.ttl`; vink de vraag af in `OPEN_VRAGEN.md`.
5. Ontbreekt er een concept (bv. een aspect), of moet een koppeling verlegd worden, leg dat dan
   vast in `voorstellen/`, niet in de registerrepo's:
   - een nieuw concept in `voorstellen/<codelijst>.ttl`, in dezelfde vorm als het register, met
     `srt:status "voorstel"`, `dct:created` en een `skos:changeNote`; s01 stopt als de URI of
     notatie intussen in het register bestaat;
   - een correctie als SPARQL Update-blok in `voorstellen/correcties.ru`, met een kopregel
     `# JJJJ-MM-DD reden`; een blok zonder effect geeft een waarschuwing.
   Pas bij publicatie (s07) komen ze in de registerrepo's.

## Een nieuwe versie van het register opnemen

Zet in `config.yml` de `commit` van de betrokken repo op de nieuwe commit met het volledige
register. Nieuwe elementen die geen criterium raken, gaan naar de taalkundige stap of naar
review, en komen dus nooit ongetoetst op de whitelist.

## Documentatiesite (MkDocs)

De ontologie `csor.ttl` wordt als website gepubliceerd met MkDocs (Material-thema). De
klassen- en eigenschappagina's, het klassendiagram en de downloads (Turtle, N-Triples, JSON-LD)
worden bij elke build uit `csor.ttl` gegenereerd door de hook `scripts/mkdocs_ontologie.py`;
enkel `docs/model.md` en `docs/changelog.md` (die `CHANGELOG.md` insluit) zijn handgeschreven.

```bash
.venv/bin/pip install --index-url https://pypi.org/simple -r requirements-docs.txt
.venv/bin/mkdocs serve          # http://127.0.0.1:8000, herlaadt bij wijzigingen aan csor.ttl
.venv/bin/mkdocs build --strict # statische site in site/
```

Publiceren gebeurt in Jenkins (`Jenkinsfile.groovy`): elke build maakt de site met
`mkdocs build --strict` (Python 3.12 in Docker, pip via Artifactory). Een build op `main` zet ze
daarna op de branch `gh-pages`, zodat GitHub Pages ze toont op
<https://milieuinfo.github.io/codelijst-csor-ontology/>.
