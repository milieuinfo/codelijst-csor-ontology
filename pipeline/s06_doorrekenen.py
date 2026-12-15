"""
s06_doorrekenen.py — rekent de status door naar parameters en parameteraspecten en schrijft de eindtabellen.

PURPOSE
-------
Een parameter kan pas gepubliceerd worden als zijn variabele, drager en soort waardebepaling
op hun plaats staan; een parameteraspect als zijn parameter en aspect dat doen. Welke
parameters en parameteraspecten moeten herschikt worden, en waarom?

DATA PROVENANCE
----------------
Register: de graph uit s01. Queries: pipeline/sparql/parameter_componenten.rq en
parameteraspect_componenten.rq. Status per element: output/tussen/status_elementen.csv (s05).

METHODOLOGY
-----------
Eerst parameters, dan parameteraspecten (die van de parameterstatus afhangen). Per element de
status van elk gekoppeld concept:
  - alle gekoppelde concepten op de whitelist          -> whitelist;
  - minstens één misplaatst of te verwijderen          -> herschikken (in misplaatst.csv, met
                                                          de rol en het concept dat verhuist);
  - anders minstens één in review                      -> review (wacht op dat concept);
  - een verplichte koppeling ontbreekt                 -> review (onvolledig).
Daarna één regel die uit de definitie van csor:ParameterAspect volgt (precies één grootheid):
  - is de variabele van de parameter zelf een grootheid (eindklasse Kwantificeerbaar- of
    KwalificeerbaarAspect, bv. V_786 pH) en heeft het parameteraspect een ander aspect dan die
    grootheid (bv. PAS_7181 'pH (standaard in water): massaconcentratie'), dan beschrijft het
    twee grootheden tegelijk en kan herschikken het niet redden    -> verwijderen.
    Is het aspect 'geen' of dezelfde grootheid (Temperatuur + temperatuur; het aspectlabel staat in
    het variabelelabel, Geleidbaarheid (25°C) + geleidbaarheid), dan blijft het
    herschikken: het parameteraspect krijgt de grootheid als aspect.
Controle: per codelijst tellen de statussen op tot het aantal elementen uit s01; anders faalt
de stap.

Kolom correctie: het blok uit voorstellen/correcties.ru dat het element zelf wijzigde (bron:
output/tussen/correcties.csv uit s01). Een element staat dan op de whitelist zoals het na de
correctie is, niet zoals het in het register staat (bv. P_3179 'pH in regen': variabele V_786 ->
V_1750). Voor een parameter of parameteraspect zonder eigen correctie, maar met een gecorrigeerd
gekoppeld concept, vermeldt de kolom dat concept ('via <rol> <notatie>').

INTERPRETATION
--------------
whitelist/<codelijst>.csv is wat gepubliceerd mag worden (s07). s07 publiceert de gecorrigeerde
graph (register + voorstellen + correcties), niet het register: een element met een correctie
staat enkel juist op de whitelist zoals het gecorrigeerd is. Een gecorrigeerd element
ongewijzigd uit het register publiceren is dus fout. Dat zou bv. P_3179 met V_786 publiceren,
en V_786 staat niet op de whitelist. misplaatst.csv is de tabel met
de foute elementen en hun bestemming; 'herschikken' betekent dat het element zelf correct is,
maar naar een concept verwijst dat verhuist. review.csv vraagt een beslissing in
beslissingen.csv.

OUTPUTS
-------
output/status.csv            alle elementen met hun eindstatus
output/whitelist/<codelijst>.csv
output/misplaatst.csv
output/review.csv
output/verwijderen.csv
(alle met de kolom correctie; de whitelists met uri, notatie, label, correctie)
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common.basis import INTERIM, OUTPUT, PREFIXES, kort, lees_csv, schrijf_csv  # noqa: E402
from s05_samenvoegen import VELDEN as VELDEN_S05  # noqa: E402

VELDEN = VELDEN_S05 + ["correctie"]

SPARQL = Path(__file__).resolve().parent / "sparql"
VERPLICHT = {"parameter": ["variabele", "drager"], "parameteraspect": ["parameter", "aspect"]}


def componenten(g, naam):
    q = (SPARQL / f"{naam}_componenten.rq").read_text(encoding="utf-8")
    uit = defaultdict(list)
    for r in g.query(PREFIXES + q):
        uit[str(r.element)].append((str(r.rol), str(r.concept)))
    return uit


def doorreken(rijen, comp, schema, status):
    for r in rijen:
        if r["schema"] != schema:
            continue
        if r["status"] in ("verwijderen", "misplaatst"):  # het element zelf is fout (beslissing): niet doorrekenen
            status[r["uri"]] = r["status"]
            continue
        koppelingen = sorted(comp.get(r["uri"], []))
        rollen = {rol for rol, _ in koppelingen}
        ontbreekt = [rol for rol in VERPLICHT[schema] if rol not in rollen]
        fout = [(rol, c) for rol, c in koppelingen if status.get(c) in ("misplaatst", "herschikken", "verwijderen")]
        wacht = [(rol, c) for rol, c in koppelingen if status.get(c, "review") == "review"]
        if fout:
            r["status"] = "herschikken"
            r["reden"] = "; ".join(f"{rol} {kort(c)} is {status[c]}" for rol, c in fout)
        elif ontbreekt:
            r["status"], r["reden"] = "review", "onvolledig: geen " + ", ".join(ontbreekt)
        elif wacht:
            r["status"] = "review"
            r["reden"] = "wacht op review van " + ", ".join(f"{rol} {kort(c)}" for rol, c in wacht)
        else:
            r["status"] = "whitelist"
        r["doelcodelijst"] = schema if r["status"] in ("whitelist", "herschikken") else ""
        status[r["uri"]] = r["status"]


GROOTHEID = {"KwantificeerbaarAspect", "KwalificeerbaarAspect"}


def twee_grootheden(rijen, comp_par, comp_pas, status):
    rij = {r["uri"]: r for r in rijen}
    variabele = {p: c for p, ks in comp_par.items() for rol, c in ks if rol == "variabele"}
    for r in rijen:
        if r["schema"] != "parameteraspect":
            continue
        ks = dict(comp_pas.get(r["uri"], []))
        v = rij.get(variabele.get(ks.get("parameter")))
        a = rij.get(ks.get("aspect"))
        if not v or not a or v["doelklasse"] not in GROOTHEID or status.get(a["uri"]) == "verwijderen":
            continue
        # dezelfde grootheid, eventueel met een referentievoorwaarde (Geleidbaarheid (25°C) + geleidbaarheid)
        if a["label"].strip().lower() in v["label"].strip().lower():
            continue
        r["status"], r["doelcodelijst"] = "verwijderen", ""
        r["reden"] = (f"twee grootheden: variabele {v['notatie']} '{v['label']}' is zelf een grootheid "
                      f"({v['doelklasse']}), en het aspect is {a['notatie']} '{a['label']}'")
        status[r["uri"]] = "verwijderen"


def correcties_koppelen(rijen, comp_par, comp_pas):
    """Vult de kolom correctie: eigen correctie, anders 'via <rol> <notatie>' voor gecorrigeerde koppelingen."""
    pad = INTERIM / "correcties.csv"
    eigen = {r["uri"]: r["correctie"] for r in lees_csv(pad)} if pad.exists() else {}
    for r in rijen:
        if r["uri"] in eigen:
            r["correctie"] = eigen[r["uri"]]
            continue
        comp = comp_par.get(r["uri"]) or comp_pas.get(r["uri"]) or []
        r["correctie"] = "; ".join(sorted({f"via {rol} {kort(u)}" for rol, u in comp if u in eigen}))


def main(g=None):
    if g is None:
        from s01_bron import laad_register
        g, _ = laad_register()
    rijen = lees_csv(INTERIM / "status_elementen.csv")
    status = {r["uri"]: r["status"] for r in rijen}
    comp_par, comp_pas = componenten(g, "parameter"), componenten(g, "parameteraspect")
    doorreken(rijen, comp_par, "parameter", status)
    doorreken(rijen, comp_pas, "parameteraspect", status)
    twee_grootheden(rijen, comp_par, comp_pas, status)
    correcties_koppelen(rijen, comp_par, comp_pas)

    # controle: elk element uit s01 (behalve collections) heeft precies één eindstatus
    verwacht = Counter(r["schema"] for r in lees_csv(INTERIM / "elementen.csv") if r["type"] != "Collection")
    gekregen = Counter(r["schema"] for r in rijen)
    if verwacht != gekregen or len({r["uri"] for r in rijen}) != len(rijen):
        raise SystemExit(f"[s06] telling klopt niet: verwacht {dict(verwacht)}, gekregen {dict(gekregen)}")

    # Columns: zie s05_samenvoegen.py; status bevat hier ook 'herschikken' (parameter of
    # parameteraspect die naar een verhuizend of te verwijderen concept verwijst).
    schrijf_csv(OUTPUT / "status.csv", rijen, VELDEN)
    for schema in sorted(verwacht):
        # Columns: uri, notatie, label = element dat in de codelijst <schema> gepubliceerd mag worden;
        # correctie = leeg als het zo in het register staat, anders de correctie (correcties.ru)
        # waarna het pas klopt: s07 moet de gecorrigeerde versie publiceren.
        schrijf_csv(OUTPUT / "whitelist" / f"{schema}.csv",
                    [r for r in rijen if r["schema"] == schema and r["status"] == "whitelist"],
                    ["uri", "notatie", "label", "correctie"])
    misplaatst_velden = VELDEN
    # Columns: zie status.csv; status = misplaatst (element hoort in doelklasse/doelcodelijst)
    # of herschikken (element zelf juist, maar een gekoppeld concept verhuist: zie reden).
    schrijf_csv(OUTPUT / "misplaatst.csv", [r for r in rijen if r["status"] in ("misplaatst", "herschikken")],
                misplaatst_velden)
    # Columns: zie status.csv; reden = waarom er geen betrouwbaar oordeel is; signalen = hints.
    schrijf_csv(OUTPUT / "review.csv", [r for r in rijen if r["status"] == "review"], misplaatst_velden)
    # Columns: zie status.csv; elementen die niets benoemen dat in het model een plaats heeft.
    schrijf_csv(OUTPUT / "verwijderen.csv", [r for r in rijen if r["status"] == "verwijderen"], misplaatst_velden)

    tel = Counter((r["schema"], r["status"]) for r in rijen)
    totaal = Counter(r["status"] for r in rijen)
    print(f"[s06] {len(rijen)} elementen: " + ", ".join(f"{s} {n}" for s, n in sorted(totaal.items())))
    nc = Counter(r["schema"] for r in rijen if r["status"] == "whitelist" and r["correctie"])
    print("      whitelist met correctie: " + (", ".join(f"{s} {n}" for s, n in sorted(nc.items())) or "geen"))
    for schema in sorted(verwacht):
        print(f"      {schema:24s} " + ", ".join(
            f"{s} {tel[(schema, s)]}" for s in ("whitelist", "misplaatst", "herschikken", "review", "verwijderen")
            if tel[(schema, s)]))
    return rijen


if __name__ == "__main__":
    main()
