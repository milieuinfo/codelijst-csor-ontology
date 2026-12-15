"""
s01_bron.py — laadt het volledige CSO-register van de vastgepinde commits in één graph.

PURPOSE
-------
Welke elementen telt het register, en in welke codelijst staan ze nu? Deze stap legt de invoer
van de hele pipeline vast: per codelijst-repo het SKOS-bestand op een vastgepinde commit.

DATA PROVENANCE
----------------
Bron: de lokale git-repo's codelijst-csor-<naam> (naast dit project), bestand
src/main/resources/.../conceptscheme/csor/<naam>/<naam>.ttl op de commit uit config.yml.
Gelezen met `git show <commit>:<pad>`, dus onafhankelijk van wat er in de working tree of op
HEAD staat (HEAD is na publicatie gefilterd).

Daarna: voorstellen/*.ttl (voorgestelde nieuwe concepten, met srt:status "voorstel") en
voorstellen/correcties.ru (SPARQL Update op bestaande elementen) uit dit project.

METHODOLOGY
-----------
1. Per repo het .ttl-bestand op de commit lezen en parsen; alles samenvoegen in één graph.
1b. voorstellen/*.ttl toevoegen. Controle: geen voorgestelde URI of skos:notation bestaat al in
    het register; anders faalt de stap (het nummer is intussen elders gebruikt).
1c. voorstellen/correcties.ru uitvoeren, blok per blok (een blok begint met '# JJJJ-MM-DD').
    Per element wordt bijgehouden welk blok het wijzigde (output/tussen/correcties.csv).
    Een blok dat geen triple wijzigt, geeft een waarschuwing.
2. Elementen = alle subjects met skos:inScheme naar een CSOR-conceptschema. Per element: URI,
   label, conceptschema (= huidige codelijst), rdf:type (zonder skos:Concept) en deprecated.
3. Controle: elk element heeft precies één conceptschema; anders faalt de stap.

INTERPRETATION
--------------
elementen.csv is de volledige lijst die de volgende stappen indelen. skos:Collections in het
schema variabele staan er ook in (type skos:Collection); die worden niet getoetst maar in s07
beperkt tot hun gewhiteliste leden.

OUTPUTS
-------
output/tussen/elementen.csv
output/tussen/bron.csv
output/tussen/correcties.csv
"""
import re
import subprocess
import sys
from collections import Counter

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, SKOS

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common.basis import INTERIM, ROOT, SRT, config, kort, schema_van, schrijf_csv  # noqa: E402

VOORSTELLEN = ROOT / "voorstellen"


def laad_register():
    """Geeft (graph, bronrijen) terug: het samengevoegde register en de gebruikte commits."""
    cfg = config()["bron"]
    basis = (ROOT / cfg["basismap"]).resolve()
    g = Graph()
    bron = []
    for schema, r in sorted(cfg["repos"].items()):
        pad = cfg["pad"].format(naam=r["naam"])
        repo = basis / r["repo"]
        res = subprocess.run(["git", "-C", str(repo), "show", f"{r['commit']}:{pad}"],
                             capture_output=True, check=False)
        if res.returncode != 0:
            raise SystemExit(f"[s01] kan {r['repo']}@{r['commit']}:{pad} niet lezen:\n"
                             f"{res.stderr.decode()[:400]}")
        deel = Graph()
        deel.parse(data=res.stdout, format="turtle")
        g += deel
        volledig = subprocess.run(["git", "-C", str(repo), "rev-parse", r["commit"]],
                                  capture_output=True, text=True, check=True).stdout.strip()
        bron.append({"schema": schema, "repo": r["repo"], "commit": volledig, "pad": pad,
                     "triples": len(deel)})
    bron += voorstellen_toevoegen(g)
    bron += correcties_uitvoeren(g)
    return g, bron


def voorstellen_toevoegen(g):
    """Voegt voorstellen/*.ttl toe; faalt als een voorgestelde URI of notatie al in het register staat."""
    rijen = []
    for pad in sorted(VOORSTELLEN.glob("*.ttl")):
        deel = Graph()
        deel.parse(pad, format="turtle")
        botsingen = []
        for s in sorted(set(deel.subjects(SKOS.inScheme, None))):
            if (s, None, None) in g:
                botsingen.append(f"{kort(s)}: URI bestaat al in het register")
            for n in deel.objects(s, SKOS.notation):
                for ander in g.subjects(SKOS.notation, n):
                    botsingen.append(f"{kort(s)}: notatie {n} al gebruikt door {ander}")
        if botsingen:
            raise SystemExit(f"[s01] {pad.name}: voorstel botst met het register; kies een vrij nummer:\n"
                             + "\n".join(botsingen))
        g += deel
        rijen.append({"schema": "voorstel", "repo": "codelijst-csor-ontology", "commit": "working tree",
                      "pad": str(pad.relative_to(ROOT)), "triples": len(deel)})
    return rijen


def correcties_uitvoeren(g):
    """Voert voorstellen/correcties.ru blok per blok uit; waarschuwt bij een blok zonder effect."""
    pad = VOORSTELLEN / "correcties.ru"
    if not pad.exists():
        return []
    tekst = pad.read_text()
    delen = re.split(r"(?m)^(?=# \d{4}-\d{2}-\d{2})", tekst)
    proloog = "\n".join(r for r in delen[0].splitlines() if r.strip().upper().startswith("PREFIX"))
    gewijzigd = 0
    geraakt = {}  # subject -> koppen van de blokken die het raakten
    for blok in delen[1:]:
        kop = blok.splitlines()[0]
        voor = set(g)
        g.update(proloog + "\n" + blok)
        na = set(g)
        verschil = (voor - na) | (na - voor)
        gewijzigd += len(verschil)
        if not verschil:
            print(f"[s01] WAARSCHUWING: correctie zonder effect: {kop}")
        for s in {t[0] for t in verschil if isinstance(t[0], URIRef)}:
            geraakt.setdefault(str(s), []).append(kop.lstrip("# ").strip())
    # Columns: uri = element dat door voorstellen/correcties.ru gewijzigd werd (als subject);
    # correctie = kopregel(s) van de blokken die het wijzigden, met ' | ' gescheiden.
    schrijf_csv(INTERIM / "correcties.csv",
                [{"uri": u, "correctie": " | ".join(k)} for u, k in sorted(geraakt.items())],
                ["uri", "correctie"])
    return [{"schema": "correcties", "repo": "codelijst-csor-ontology", "commit": "working tree",
             "pad": str(pad.relative_to(ROOT)), "triples": gewijzigd}]


def label(g, s):
    nl = [o for o in g.objects(s, SKOS.prefLabel) if isinstance(o, Literal) and o.language == "nl"]
    alle = nl or list(g.objects(s, SKOS.prefLabel))
    return str(sorted(alle)[0]) if alle else ""


def elementen(g):
    rijen = []
    fouten = []
    for s in set(g.subjects(SKOS.inScheme, None)):
        schemas = sorted({schema_van(o) for o in g.objects(s, SKOS.inScheme)} - {None})
        if len(schemas) != 1:
            fouten.append(f"{s}: {schemas}")
            continue
        types = sorted(kort(t) for t in g.objects(s, RDF.type) if t != SKOS.Concept)
        dep = any(str(o).lower() in ("true", "1") for o in g.objects(s, OWL.deprecated))
        voorstel = (s, SRT.status, Literal("voorstel")) in g
        rijen.append({"uri": str(s), "notatie": kort(s), "label": label(g, s), "schema": schemas[0],
                      "type": "|".join(types), "deprecated": "ja" if dep else "",
                      "herkomst": "voorstel" if voorstel else "register"})
    if fouten:
        raise SystemExit("[s01] elementen zonder precies één CSOR-conceptschema:\n" + "\n".join(fouten[:20]))
    return rijen


def main(g=None):
    bron = None
    if g is None:
        g, bron = laad_register()
    rijen = elementen(g)
    # Columns: uri = element; notatie = laatste padsegment (V_13); label = skos:prefLabel (nl);
    # schema = huidige codelijst (conceptschema); type = rdf:type(s) zonder skos:Concept, met | gescheiden;
    # deprecated = 'ja' als owl:deprecated true, anders leeg;
    # herkomst = 'register' (vastgepinde commit) of 'voorstel' (voorstellen/*.ttl, nog niet in het register).
    schrijf_csv(INTERIM / "elementen.csv", rijen,
                ["uri", "notatie", "label", "schema", "type", "deprecated", "herkomst"])
    if bron:
        # Columns: schema = codelijst (of 'voorstel' / 'correcties'); repo = git-repo;
        # commit = volledige sha die gelezen werd ('working tree' voor dit project);
        # pad = bestand in de repo; triples = aantal triples in dat bestand (bij correcties:
        # aantal verwijderde + toegevoegde triples).
        schrijf_csv(INTERIM / "bron.csv", bron, ["schema", "repo", "commit", "pad", "triples"])
    tel = Counter(r["schema"] for r in rijen)
    nv = sum(r["herkomst"] == "voorstel" for r in rijen)
    print(f"[s01] {len(g)} triples, {len(rijen)} elementen, waarvan {nv} voorgesteld")
    for s, n in sorted(tel.items()):
        print(f"      {s:24s} {n:6d}")
    return g, rijen


if __name__ == "__main__":
    main()
