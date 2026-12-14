"""
s02_criteria.py — past de deterministische criteria uit csor-criteria.ttl toe op elk element.

PURPOSE
-------
Welke elementen kunnen zonder taalkundig oordeel ingedeeld worden, en bij welke klasse? Een
InChIKey maakt een variabele een stof, EC50 in de soort waardebepaling is een grootheid, PM10 als
drager is een beperking, enzovoort.

DATA PROVENANCE
----------------
Register: de graph uit s01 (vastgepinde commits, zie config.yml).
Criteria: src/main/resources/.../ns/csor/csor-criteria.ttl (srt:Criterium met SPARQL-query).

METHODOLOGY
-----------
1. Elke criterium-query draait op de lokale registergraph; enkel resultaten die in de codelijst
   van het criterium liggen, tellen.
2. Per element:
   - harde criteria die allemaal dezelfde doelklasse geven -> beslist (bron: criterium);
   - harde criteria die elkaar tegenspreken -> 'conflict' (gaat naar review);
   - geen hard criterium, wel een standaardcriterium -> beslist;
   - anders 'onbeslist': naar de taalkundige stap (s03) als de codelijst srt:taalkundig true
     heeft, anders naar review.
   Signalen beslissen niets; ze worden per element meegegeven aan s03 en aan de eindtabellen.
3. skos:Collections worden niet ingedeeld (zie s07).

INTERPRETATION
--------------
Hoe groter het aandeel 'beslist', hoe minder de pipeline van de modellen afhangt. Een
conflict wijst op een criterium dat te ruim is, of op een element dat werkelijk twee dingen
benoemt; beide verdienen een blik.

OUTPUTS
-------
output/tussen/criteria_treffers.csv   (elk criterium x element)
output/tussen/indeling_criteria.csv   (per element de uitkomst van deze stap)
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common.basis import INTERIM, PREFIXES, lees_csv, schrijf_csv  # noqa: E402
from common.ontologie import Ontologie  # noqa: E402


def main(g=None, ont=None):
    if g is None:
        from s01_bron import laad_register
        g, _ = laad_register()
    ont = ont or Ontologie()
    elementen = {r["uri"]: r for r in lees_csv(INTERIM / "elementen.csv") if r["type"] != "Collection"}

    treffers = []
    for c in ont.criteria:
        if c.codelijst not in ont.codelijsten:
            raise SystemExit(f"[s02] criterium {c.naam}: onbekende codelijst {c.codelijst}")
        for row in g.query(PREFIXES + c.query):
            el = str(row.element)
            if el not in elementen or elementen[el]["schema"] != c.codelijst:
                continue
            d = row.asdict()
            treffers.append({"uri": el, "criterium": c.naam, "sterkte": c.sterkte,
                             "doelklasse": ont.klasnaam(c.doelklasse),
                             "doelconcept": str(d.get("doelconcept", "") or ""),
                             "reden": str(d.get("reden", "") or c.label)})

    per_el = defaultdict(list)
    for t in treffers:
        per_el[t["uri"]].append(t)

    rijen = []
    for uri, e in elementen.items():
        ts = per_el.get(uri, [])
        hard = [t for t in ts if t["sterkte"] == "Hard"]
        std = [t for t in ts if t["sterkte"] == "Standaard"]
        sig = [t for t in ts if t["sterkte"] == "Signaal"]
        if hard:
            klassen = sorted({t["doelklasse"] for t in hard})
            uitkomst = "beslist" if len(klassen) == 1 else "conflict"
            gekozen = hard
        elif std:
            klassen = sorted({t["doelklasse"] for t in std})
            uitkomst = "beslist" if len(klassen) == 1 else "conflict"
            gekozen = std
        else:
            klassen, gekozen = [], []
            uitkomst = "onbeslist" if ont.codelijsten[e["schema"]].taalkundig else "geen_regel"
        rijen.append({
            "uri": uri, "notatie": e["notatie"], "label": e["label"], "schema": e["schema"],
            "uitkomst": uitkomst, "doelklasse": "|".join(klassen),
            "doelconcept": "|".join(sorted({t["doelconcept"] for t in gekozen if t["doelconcept"]})),
            "criteria": "|".join(sorted(t["criterium"] for t in gekozen)),
            "signalen": "; ".join(sorted(f"{t['doelklasse']}"
                                         + (f" ({t['doelconcept'].rsplit('/', 1)[-1]})" if t["doelconcept"] else "")
                                         + f": {t['reden']}" for t in sig)),
        })

    # Columns: uri = element; criterium = naam van het criterium (csor-criteria.ttl);
    # sterkte = Hard/Standaard/Signaal; doelklasse = korte klassennaam; doelconcept = bestaand
    # concept waar het element naartoe kan (leeg = geen); reden = label of reden van het criterium.
    schrijf_csv(INTERIM / "criteria_treffers.csv", treffers,
                ["uri", "criterium", "sterkte", "doelklasse", "doelconcept", "reden"])
    # Columns: uri/notatie/label/schema = element; uitkomst = beslist | conflict | onbeslist (naar s03)
    # | geen_regel (codelijst zonder taalkundige toets, naar review); doelklasse = klasse(n) volgens
    # de beslissende criteria (| bij conflict); doelconcept = bestaand doelconcept; criteria = de
    # beslissende criteria; signalen = niet-beslissende hints voor s03 en de eindtabellen.
    schrijf_csv(INTERIM / "indeling_criteria.csv", rijen,
                ["uri", "notatie", "label", "schema", "uitkomst", "doelklasse", "doelconcept", "criteria", "signalen"])

    print(f"[s02] {len(ont.criteria)} criteria, {len(treffers)} treffers op {len(rijen)} elementen")
    tel = Counter((r["schema"], r["uitkomst"]) for r in rijen)
    for schema in sorted({s for s, _ in tel}):
        delen = ", ".join(f"{u} {tel[(schema, u)]}" for u in ("beslist", "conflict", "onbeslist", "geen_regel") if tel[(schema, u)])
        print(f"      {schema:24s} {delen}")
    per_crit = Counter(t["criterium"] for t in treffers)
    for k, n in sorted(per_crit.items()):
        print(f"      criterium {k:28s} {n:6d}")
    return rijen


if __name__ == "__main__":
    main()
