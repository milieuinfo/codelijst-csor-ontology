"""
s05_samenvoegen.py — bepaalt per element de doelklasse en de status (whitelist, misplaatst, review, verwijderen).

PURPOSE
-------
Waar hoort elk element thuis, en staat het daar al? Deze stap legt de drie bronnen van oordeel
samen en vergelijkt de doelklasse met de klassen die in de huidige codelijst thuishoren
(srt:toegelatenKlasse).

DATA PROVENANCE
----------------
Input: output/tussen/indeling_criteria.csv (s02), output/tussen/llm_consensus.csv (s03/s04,
optioneel: ontbreekt het, dan gaan de onbesliste elementen naar review), beslissingen.csv
(manueel), en csor-criteria.ttl (toegelaten klassen per codelijst).

METHODOLOGY
-----------
Prioriteit van de bronnen, per element:
  1. beslissingen.csv;
  2. een beslissend criterium (s02);
  3. de consensus van de modellen (s03), volgens de ijking (s04, output/tussen/ijking.json):
     geslaagd -> telt; onvoldoende of geen ijking -> telt, bron 'modellen (niet geijkt)';
     gezakt -> telt niet, naar review;
  4. anders review (criteria in conflict, modellen oneens of onzeker, of nog niet beoordeeld).
Status:
  - whitelist:   doelklasse hoort bij de huidige codelijst;
  - verwijderen: doelklasse is Verwijderen;
  - misplaatst:  een andere doelklasse; doelcodelijst = de codelijst waar die klasse thuishoort,
                 'meerdere codelijsten' (Opsplitsen) of 'buiten CSOR';
  - review:      geen betrouwbaar oordeel.
Parameters en parameteraspecten krijgen hier hun eigen klasse; s06 rekent hun status door.
Nieuwe elementen die geen criterium raken en niet taalkundig beoordeeld zijn, komen dus nooit
op de whitelist.

INTERPRETATION
--------------
status_elementen.csv is een tussenresultaat; de eindtabellen komen uit s06.

OUTPUTS
-------
output/tussen/status_elementen.csv
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common.basis import INTERIM, ROOT, lees_csv, schrijf_csv  # noqa: E402
from common.ontologie import Ontologie  # noqa: E402

VELDEN = ["uri", "notatie", "label", "schema", "status", "huidige_klasse", "doelklasse", "doelcodelijst",
          "doelconcept", "bron", "zekerheid", "reden", "signalen"]


def doelcodelijsten(ont):
    """klasse-uri -> codelijst waar ze thuishoort (eerste in alfabetische volgorde)."""
    uit = {}
    for schema, c in sorted(ont.codelijsten.items()):
        for k in c.toegelaten:
            uit.setdefault(k, schema)
    return uit


def lees_beslissingen(ont):
    uit = {}
    for r in lees_csv(ROOT / "beslissingen.csv"):
        if r["doelklasse"] == "Review":  # bewust open gehouden: geen klasse, wel een beslissing
            uit[r["uri"]] = r
            continue
        try:
            ont.uri_van_naam(r["doelklasse"])
        except KeyError:
            raise SystemExit(f"[s05] beslissingen.csv: onbekende doelklasse '{r['doelklasse']}' voor {r['uri']}")
        uit[r["uri"]] = r
    return uit


def main(ont=None):
    ont = ont or Ontologie()
    crit = lees_csv(INTERIM / "indeling_criteria.csv")
    besl = lees_beslissingen(ont)
    llm_pad = INTERIM / "llm_consensus.csv"
    llm = {r["uri"]: r for r in lees_csv(llm_pad)} if llm_pad.exists() else {}
    naar_codelijst = doelcodelijsten(ont)
    # Status van de ijking (s04): geslaagd -> consensus telt; gezakt -> alle modeloordelen naar
    # review; onvoldoende of geen ijking -> consensus telt, met de bron gemarkeerd als niet geijkt;
    # verouderd -> consensus van de vorige modelrun telt, gemarkeerd als verouderd.
    ijk_pad = INTERIM / "ijking.json"
    ijking = json.loads(ijk_pad.read_text(encoding="utf-8"))["status"] if ijk_pad.exists() else "geen"
    bron_llm = {"geslaagd": "modellen",
                "verouderd": "modellen (verouderd: definities gewijzigd sinds de modelrun)"}.get(
        ijking, "modellen (niet geijkt)")

    rijen = []
    for c in crit:
        schema = c["schema"]
        huidig = "|".join(ont.klasnaam(k) for k in ont.codelijsten[schema].toegelaten)
        doel, bron, zekerheid, reden, doelconcept = "", "", "", "", c["doelconcept"]
        if c["uri"] in besl:
            b = besl[c["uri"]]
            doel, bron, zekerheid = b["doelklasse"], "beslissing", "hoog"
            doelconcept = b.get("doelconcept") or doelconcept
            reden = f"{b['motivering']} ({b['door']}, {b['datum']})"
            if doel == "Review":  # bewust open: wint van criteria en modellen, status review
                doel, zekerheid = "", ""
        elif c["uitkomst"] == "beslist":
            doel, bron, zekerheid = c["doelklasse"], "criterium:" + c["criteria"], "hoog"
            reden = c["criteria"]
        elif c["uitkomst"] == "conflict":
            bron, reden = "criteria", f"criteria spreken elkaar tegen: {c['doelklasse']} ({c['criteria']})"
        elif c["uitkomst"] == "geen_regel":
            bron, reden = "", "geen criterium en geen taalkundige toets voor deze codelijst"
        elif c["uri"] in llm:
            m = llm[c["uri"]]
            if ijking == "gezakt":
                bron, reden = "modellen", f"ijking gezakt: modeloordeel niet gebruikt ({m['klasse']})"
            elif m["consensus"] == "ja":
                doel, bron, zekerheid, reden = m["klasse"], bron_llm, m["zekerheid"], m["motivering"]
            else:
                bron, reden = bron_llm, f"modellen oneens of onzeker: {m['motivering']}"
        else:
            reden = "nog niet taalkundig beoordeeld"

        if not doel:
            status = "review"
            doelcodelijst = ""
        else:
            k_uri = ont.uri_van_naam(doel)
            if ont.toegelaten(schema, k_uri):
                status, doelcodelijst = "whitelist", schema
            elif doel == "Verwijderen":
                status, doelcodelijst = "verwijderen", ""
            else:
                status = "misplaatst"
                doelcodelijst = ("meerdere codelijsten" if doel == "Opsplitsen"
                                 else naar_codelijst.get(k_uri, "buiten CSOR"))
        rijen.append({"uri": c["uri"], "notatie": c["notatie"], "label": c["label"], "schema": schema,
                      "status": status, "huidige_klasse": huidig, "doelklasse": doel,
                      "doelcodelijst": doelcodelijst, "doelconcept": doelconcept, "bron": bron,
                      "zekerheid": zekerheid, "reden": reden, "signalen": c["signalen"]})

    # Columns: uri/notatie/label/schema = element en huidige codelijst; status = whitelist |
    # misplaatst | review | verwijderen; huidige_klasse = klasse(n) die in de huidige codelijst
    # thuishoren; doelklasse = waar het element volgens de ontologie hoort (leeg bij review);
    # doelcodelijst = codelijst van de doelklasse, of 'buiten CSOR'; doelconcept = bestaand concept
    # waar het naartoe kan; bron = beslissing | criterium:<naam> | modellen | modellen (niet geijkt); zekerheid = hoog/middel/laag;
    # reden = motivering; signalen = niet-beslissende hints uit s02.
    schrijf_csv(INTERIM / "status_elementen.csv", rijen, VELDEN)
    tel = Counter((r["schema"], r["status"]) for r in rijen)
    print(f"[s05] {len(rijen)} elementen, {len(besl)} beslissingen, {len(llm)} modeloordelen")
    for schema in sorted({s for s, _ in tel}):
        print(f"      {schema:24s} " + ", ".join(f"{s} {tel[(schema, s)]}" for s in
                                                ("whitelist", "misplaatst", "review", "verwijderen") if tel[(schema, s)]))
    return rijen


if __name__ == "__main__":
    main()
