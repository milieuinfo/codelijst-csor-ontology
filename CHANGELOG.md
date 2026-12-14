# Changelog — csor.ttl en csor-criteria.ttl

Elke wijziging aan een definitie of criterium komt hier, met datum en reden. De volgende run
van de pipeline toont in `output/verschil.csv` welke elementen daardoor verschuiven.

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
