"""Genereert de MkDocs-pagina's van de CSOR-ontologie uit csor.ttl.

Twee manieren van gebruik:
  * als MkDocs-hook (mkdocs.yml: hooks: [scripts/mkdocs_ontologie.py]): bij elke
    `mkdocs build` of `mkdocs serve` worden de pagina's opnieuw opgebouwd en wordt de
    navigatie ingevuld;
  * los: `.venv/bin/python scripts/mkdocs_ontologie.py` schrijft enkel de pagina's.

Alleen bestanden waarvan de inhoud verandert, worden herschreven, zodat `mkdocs serve`
niet in een herlaadlus belandt. De gegenereerde bestanden staan in .gitignore; csor.ttl blijft
de enige bron van waarheid.
"""
from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.collection import Collection
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS, XSD

ROOT = Path(__file__).resolve().parent.parent
TTL = ROOT / "src/main/resources/be/vlaanderen/omgeving/data/ns/csor/csor.ttl"
DOCS = ROOT / "docs"
CSOR = "https://data.omgeving.vlaanderen.be/ns/csor#"

PREFIXEN = {
    "csor": CSOR,
    "owl": str(OWL),
    "rdf": str(RDF),
    "rdfs": str(RDFS),
    "skos": str(SKOS),
    "xsd": str(XSD),
    "dcterms": str(DCTERMS),
    "dc": "http://purl.org/dc/elements/1.1/",
    "prov": "http://www.w3.org/ns/prov#",
    "pubchemrdf": "https://pubchem.ncbi.nlm.nih.gov/rest/rdf/",
    "iadopt": "https://w3id.org/iadopt/ont/",
    "sosa": "http://www.w3.org/ns/sosa/",
}

GROEP_ENKELVOUD = {
    "Codelijstklassen": "codelijstklasse",
    "Deelklassen": "deelklasse",
    "Afleidingen en hulpklassen": "afleiding of hulpklasse",
    "Overige klassen": "overige klasse",
}

# Mapjes die volledig door dit script beheerd worden, en losse gegenereerde bestanden.
GEN_MAPPEN = ["klassen", "eigenschappen", "downloads"]
GEN_BESTANDEN = ["index.md", "diagram.md", "iadopt.md"]


# --------------------------------------------------------------------------------------------
# Hulpfuncties
# --------------------------------------------------------------------------------------------

def curie(iri) -> str:
    s = str(iri)
    for p, ns in PREFIXEN.items():
        if s.startswith(ns):
            return f"{p}:{s[len(ns):]}"
    return f"<{s}>"


def lokaal(iri) -> str:
    return str(iri)[len(CSOR):]


def is_csor(iri) -> bool:
    return isinstance(iri, URIRef) and str(iri).startswith(CSOR) and str(iri) != CSOR


def tekst(g: Graph, s, p) -> str | None:
    """Eerste waarde, bij voorkeur Nederlands."""
    waarden = list(g.objects(s, p))
    if not waarden:
        return None
    nl = [w for w in waarden if isinstance(w, Literal) and w.language == "nl"]
    return str((nl or waarden)[0])


def escape(t: str) -> str:
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("*", r"\*").replace("|", r"\|").replace("\n", " "))


def kardinaliteit(soort: str, n: int) -> tuple[str, str]:
    """(leesbare tekst, UML-multipliciteit)."""
    if soort == "cardinality":
        return (f"precies {n}", str(n))
    if soort == "minCardinality":
        return (f"minstens {n}", f"{n}..*")
    return (f"hoogstens {n}", f"0..{n}")


class Ontologie:
    def __init__(self, pad: Path):
        self.g = g = Graph()
        g.parse(pad)
        self.klassen = sorted(
            {s for s in g.subjects(RDF.type, OWL.Class) if is_csor(s)}, key=lokaal
        )
        self.eigenschappen = sorted(
            {
                s
                for t in (OWL.ObjectProperty, OWL.DatatypeProperty, RDF.Property)
                for s in g.subjects(RDF.type, t)
                if is_csor(s)
            },
            key=lambda x: lokaal(x).lower(),
        )
        # restricties: klasse -> [(property, soort, n)]
        self.restricties: dict = defaultdict(list)
        for k, r in g.subject_objects(RDFS.subClassOf):
            if isinstance(r, BNode) and (r, RDF.type, OWL.Restriction) in g:
                p = g.value(r, OWL.onProperty)
                for soort in ("cardinality", "minCardinality", "maxCardinality"):
                    n = g.value(r, OWL[soort])
                    if n is not None:
                        self.restricties[k].append((p, soort, int(n)))
        for k in self.restricties:
            self.restricties[k].sort(key=lambda t: lokaal(t[0]) if is_csor(t[0]) else curie(t[0]))
        # disjuncte groepen
        self.disjunct: list[list] = []
        for b in g.subjects(RDF.type, OWL.AllDisjointClasses):
            self.disjunct.append(list(Collection(g, g.value(b, OWL.members))))

    # --- klassen ---------------------------------------------------------------------------
    def superklassen(self, k):
        return [o for o in self.g.objects(k, RDFS.subClassOf) if isinstance(o, URIRef)]

    def subklassen(self, k):
        return sorted(
            (s for s in self.g.subjects(RDFS.subClassOf, k) if is_csor(s)), key=lokaal
        )

    def groep(self, k) -> str:
        sup = self.superklassen(k)
        if SKOS.Concept in sup:
            return "Codelijstklassen"
        if any(is_csor(s) for s in sup):
            return "Deelklassen"
        if any(str(s).startswith(PREFIXEN["iadopt"]) for s in sup):
            return "Overige klassen"
        return "Afleidingen en hulpklassen"

    # --- eigenschappen ---------------------------------------------------------------------
    def bereik(self, p) -> list:
        """Lijst van bereikklassen; een owl:unionOf wordt uitgevouwen."""
        uit = []
        for r in self.g.objects(p, RDFS.range):
            if isinstance(r, BNode):
                lst = self.g.value(r, OWL.unionOf)
                if lst is not None:
                    uit.extend(Collection(self.g, lst))
            else:
                uit.append(r)
        return uit

    def domein(self, p) -> list:
        return list(self.g.objects(p, RDFS.domain))

    def gebruikt_op(self, p) -> list:
        """Klassen met een restrictie op p, plus het rdfs:domain."""
        ks = {k for k, rs in self.restricties.items() for (q, _, _) in rs if q == p}
        ks.update(d for d in self.domein(p) if is_csor(d))
        return sorted(ks, key=lokaal)

    def soort(self, p) -> str:
        if (p, RDF.type, OWL.ObjectProperty) in self.g:
            return "ObjectProperty"
        if (p, RDF.type, OWL.DatatypeProperty) in self.g:
            return "DatatypeProperty"
        return "Property"

    def inverse(self, p) -> list:
        return sorted(
            set(self.g.objects(p, OWL.inverseOf)) | set(self.g.subjects(OWL.inverseOf, p)),
            key=str,
        )

    def label(self, x) -> str:
        return tekst(self.g, x, RDFS.label) or (lokaal(x) if is_csor(x) else curie(x))


# --------------------------------------------------------------------------------------------
# Links
# --------------------------------------------------------------------------------------------

def link(o: Ontologie, iri, vanuit: str) -> str:
    """Markdown-link naar een klasse of eigenschap; vanuit = map van de huidige pagina ('' of 'klassen')."""
    if is_csor(iri):
        if iri in o.klassen:
            doel = f"klassen/{lokaal(iri)}.md"
        elif iri in o.eigenschappen:
            doel = f"eigenschappen/{lokaal(iri)}.md"
        else:
            return f"`{curie(iri)}`"
        pad = ("../" if vanuit else "") + doel
        return f"[`{curie(iri)}`]({pad})"
    return f"[`{curie(iri)}`]({iri})"


def linkify(o: Ontologie, t: str, vanuit: str) -> str:
    """Vervangt csor:Naam in lopende tekst door een link."""
    t = escape(t)
    bekend = {lokaal(x): x for x in o.klassen + o.eigenschappen}

    def vervang(m):
        naam = m.group(1)
        return link(o, bekend[naam], vanuit) if naam in bekend else m.group(0)

    return re.sub(r"(?<![\w`/])csor:([A-Za-z][A-Za-z0-9]*)", vervang, t)


# --------------------------------------------------------------------------------------------
# Pagina's
# --------------------------------------------------------------------------------------------

def term_tabel(rijen) -> str:
    """Definitietabel in de stijl van de W3C-vocabularia: kop links, waarde rechts."""
    uit = ['<div class="term-def" markdown>', "", "| | |", "|---|---|"]
    for kop, waarde in rijen:
        if waarde:
            uit.append(f"| {kop} | {waarde} |")
    uit += ["", "</div>", ""]
    return "\n".join(uit)


def tekstrijen(o, x, vanuit) -> list:
    def t(pred):
        w = tekst(o.g, x, pred)
        return linkify(o, w, vanuit) if w else None

    return [
        ("Definitie", t(SKOS.definition)),
        ("Toelichting", t(SKOS.scopeNote)),
        ("Voorbeelden", t(SKOS.example)),
        ("Opmerking", t(RDFS.comment)),
    ]


def lijst(o, iris, vanuit, sep=", ") -> str:
    return sep.join(link(o, i, vanuit) for i in iris)


def mermaid_id(iri) -> str:
    return lokaal(iri) if is_csor(iri) else re.sub(r"\W", "_", curie(iri))


def klasse_pagina(o: Ontologie, k) -> str:
    v = "klassen"
    rs = o.restricties.get(k, [])
    sup = o.superklassen(k)
    sub = o.subklassen(k)
    disj = [m for groep in o.disjunct if k in groep for m in groep if m != k]
    regels = [f"# Klasse: {o.label(k)}\n"]
    regels.append(term_tabel(
        [("IRI", f"`{k}`"), ("Soort", GROEP_ENKELVOUD[o.groep(k)])]
        + tekstrijen(o, k, v)
        + [
            ("Subklasse van", lijst(o, sup, v)),
            ("Superklasse van", lijst(o, sub, v)),
            ("Disjunct met", lijst(o, disj, v)),
        ]
    ))

    if rs:
        regels.append("## Restricties\n")
        regels.append("| Eigenschap | Kardinaliteit | Bereik |")
        regels.append("|---|---|---|")
        for p, soort, n in rs:
            bereik = lijst(o, o.bereik(p), v) or "–"
            regels.append(f"| {link(o, p, v)} | {kardinaliteit(soort, n)[0]} | {bereik} |")
        regels.append("")

    met_domein = [p for p in o.eigenschappen if k in o.domein(p)
                  and p not in {q for q, _, _ in rs}]
    if met_domein:
        regels.append("## In domein van\n")
        regels.append("| Eigenschap | Bereik |")
        regels.append("|---|---|")
        for p in met_domein:
            regels.append(f"| {link(o, p, v)} | {lijst(o, o.bereik(p), v) or '–'} |")
        regels.append("")

    inkomend = [p for p in o.eigenschappen if k in o.bereik(p)]
    if inkomend:
        regels.append("## In bereik van\n")
        regels.append("| Eigenschap | Gebruikt op |")
        regels.append("|---|---|")
        for p in inkomend:
            regels.append(f"| {link(o, p, v)} | {lijst(o, o.gebruikt_op(p), v) or '–'} |")
        regels.append("")

    # klein diagram met de uitgaande objectrelaties
    pijlen = []
    for p, soort, n in rs:
        for b in o.bereik(p):
            if is_csor(b):
                pijlen.append(
                    f'    {mermaid_id(k)} --> "{kardinaliteit(soort, n)[1]}" {mermaid_id(b)} : {lokaal(p)}'
                )
    for s_ in sub:
        pijlen.append(f"    {mermaid_id(k)} <|-- {mermaid_id(s_)}")
    for s_ in sup:
        if is_csor(s_):
            pijlen.append(f"    {mermaid_id(s_)} <|-- {mermaid_id(k)}")
    if pijlen:
        regels.append("## Diagram\n")
        regels.append("```mermaid\nclassDiagram\n" + "\n".join(pijlen) + "\n```\n")

    return "\n".join(regels)


def eigenschap_pagina(o: Ontologie, p) -> str:
    v = "eigenschappen"
    ber = o.bereik(p)
    regels = [f"# Eigenschap: {o.label(p)}\n"]
    regels.append(term_tabel(
        [("IRI", f"`{p}`"), ("Soort", f"`owl:{o.soort(p)}`" if o.soort(p) != "Property" else "`rdf:Property`")]
        + tekstrijen(o, p, v)
        + [
            ("Domein", lijst(o, o.domein(p), v)),
            ("Gebruikt op", lijst(o, o.gebruikt_op(p), v)),
            ("Bereik", lijst(o, ber, v, sep=" of ")),
            ("Subeigenschap van", lijst(o, o.g.objects(p, RDFS.subPropertyOf), v)),
            ("Supereigenschap van", lijst(o, sorted(o.g.subjects(RDFS.subPropertyOf, p), key=str), v)),
            ("Inverse van", lijst(o, o.inverse(p), v)),
        ]
    ))

    rij = [(k, soort, n) for k, rs in o.restricties.items() for (q, soort, n) in rs if q == p]
    if rij:
        regels.append("## Restricties\n")
        regels.append("| Klasse | Kardinaliteit |")
        regels.append("|---|---|")
        for k, soort, n in sorted(rij, key=lambda t: lokaal(t[0])):
            regels.append(f"| {link(o, k, v)} | {kardinaliteit(soort, n)[0]} |")
        regels.append("")
    return "\n".join(regels)


def klassen_index(o: Ontologie) -> str:
    regels = ["# Klassen\n",
              f"De ontologie definieert {len(o.klassen)} klassen.\n"]
    groepen = defaultdict(list)
    for k in o.klassen:
        groepen[o.groep(k)].append(k)
    for naam in ("Codelijstklassen", "Deelklassen", "Afleidingen en hulpklassen", "Overige klassen"):
        if not groepen[naam]:
            continue
        regels.append(f"## {naam}\n")
        regels.append("| Klasse | Superklasse | Beschrijving |")
        regels.append("|---|---|---|")
        for k in groepen[naam]:
            sup = ", ".join(link(o, s, "klassen") for s in o.superklassen(k)
                            if s != SKOS.Concept or naam == "Codelijstklassen")
            kort = tekst(o.g, k, RDFS.comment) or tekst(o.g, k, SKOS.definition) or ""
            kort = escape(kort.split(". ")[0].rstrip(".")) + "."
            regels.append(f"| [{o.label(k)}]({lokaal(k)}.md) | {sup} | {kort} |")
        regels.append("")
    return "\n".join(regels)


def eigenschappen_index(o: Ontologie) -> str:
    regels = ["# Eigenschappen\n",
              f"De ontologie definieert {len(o.eigenschappen)} eigenschappen.\n"]
    for soort, titel in (("ObjectProperty", "Objecteigenschappen"),
                         ("DatatypeProperty", "Datatype-eigenschappen")):
        ps = [p for p in o.eigenschappen if o.soort(p) == soort]
        regels.append(f"## {titel}\n")
        regels.append("| Eigenschap | Gebruikt op | Bereik |")
        regels.append("|---|---|---|")
        for p in ps:
            op = ", ".join(link(o, d, "eigenschappen") for d in o.gebruikt_op(p)) or "–"
            ber = ", ".join(link(o, b, "eigenschappen") for b in o.bereik(p)) or "–"
            regels.append(f"| [`{curie(p)}`]({lokaal(p)}.md) | {op} | {ber} |")
        regels.append("")
    return "\n".join(regels)


def diagram(o: Ontologie) -> str:
    """Volledig klassendiagram: overerving en relaties uit restricties en domein/bereik."""
    regels = ["classDiagram", "    direction LR"]
    attributen = defaultdict(list)
    relaties = []
    gezien = set()
    for k in o.klassen:
        for p, soort, n in o.restricties.get(k, []):
            ber = o.bereik(p)
            mult = kardinaliteit(soort, n)[1]
            if o.soort(p) == "DatatypeProperty" or not ber or not all(is_csor(b) for b in ber):
                naam = lokaal(p) if is_csor(p) else curie(p)
                t = curie(ber[0]).split(":")[-1] if ber else ""
                attributen[k].append(f"{naam} [{mult}] {t}".rstrip())
                continue
            for b in ber:
                relaties.append(f'    {mermaid_id(k)} --> "{mult}" {mermaid_id(b)} : {lokaal(p)}')
                gezien.add((k, p, b))
    for p in o.eigenschappen:
        for d in o.domein(p):
            if not is_csor(d):
                continue
            ber = o.bereik(p)
            if o.soort(p) == "DatatypeProperty":
                attributen[d].append(f"{lokaal(p)} {curie(ber[0]).split(':')[-1] if ber else ''}")
                continue
            for b in ber:
                if is_csor(b) and (d, p, b) not in gezien:
                    relaties.append(f"    {mermaid_id(d)} --> {mermaid_id(b)} : {lokaal(p)}")
    for k in o.klassen:
        for s in o.superklassen(k):
            if is_csor(s):
                relaties.append(f"    {mermaid_id(s)} <|-- {mermaid_id(k)}")
    for k in o.klassen:
        if attributen[k]:
            regels.append(f"    class {mermaid_id(k)} {{")
            regels.extend(f"        +{a}" for a in attributen[k])
            regels.append("    }")
        else:
            regels.append(f"    class {mermaid_id(k)}")
    regels.extend(relaties)
    return "\n".join(regels)


def diagram_pagina(o: Ontologie) -> str:
    return (
        "---\nhide:\n  - navigation\n  - toc\n---\n\n"
        "# Klassendiagram\n\n"
        "Het diagram toont de klassen van de ontologie met hun overerving en de relaties uit de "
        "kardinaliteitsrestricties en `rdfs:domain`/`rdfs:range`. Datatype-eigenschappen staan als "
        "attribuut in de klasse. Eigenschappen zonder restrictie of domein (bv. "
        "`csor:heeftAfleiding`) ontbreken.\n\n"
        "!!! tip\n\n    Gebruik de zoomfunctie van de browser om details te lezen. Elke klasse heeft "
        "ook een eigen pagina met een kleiner diagram.\n\n"
        f"```mermaid\n{diagram(o)}\n```\n"
    )


def iadopt_pagina(o: Ontologie) -> str:
    v = ""
    regels = [
        "# Alignering met I-ADOPT en SOSA\n",
        "CSOR splitst een observatie in onafhankelijke dimensies, die overeenkomen met de "
        "componenten van [I-ADOPT](https://w3id.org/iadopt/ont/) 1.1.0. De alignering is "
        "overgenomen uit OSLOthema-SSNSOSA-VL (2026-10-08). De I-ADOPT-ontologie zelf wordt niet "
        "geladen: de axioma's leggen geen restricties op de data.\n",
        "## Gealigneerde klassen en eigenschappen\n",
        "Enkel klassen waarvan **elke** instantie de I-ADOPT-rol heeft, zijn gealigneerd.\n",
        "| CSOR | Externe superklasse of -eigenschap |",
        "|---|---|",
    ]
    for k in o.klassen + o.eigenschappen:
        ext = [s for s in list(o.g.objects(k, RDFS.subClassOf)) + list(o.g.objects(k, RDFS.subPropertyOf))
               if isinstance(s, URIRef) and not is_csor(s) and s != SKOS.Concept]
        if ext:
            regels.append(f"| {link(o, k, v)} | " + ", ".join(link(o, e, v) for e in ext) + " |")
    regels.append("")
    regels.append(
        "## Bewust niet gealigneerd\n\n"
        "Een deel van de instanties heeft de I-ADOPT-rol niet:\n\n"
        "| CSOR | Niet | Reden |\n|---|---|---|\n"
        "| [`csor:Variabele`](klassen/Variabele.md) | `iadopt:Entity` | eigenschappen, toetsen, rekenregels |\n"
        "| [`csor:SoortWaardebepaling`](klassen/SoortWaardebepaling.md) | `iadopt:Constraint` | methoden, toestellen, projecten |\n"
        "| [`csor:Parameter`](klassen/Parameter.md) | `iadopt:Variable` | geen grootheid |\n\n"
        "`heeftVariabele`, `heeftDrager` en `heeftSoortWaardebepaling` hangen aan de parameter, niet "
        "aan het parameteraspect: de I-ADOPT-componenten worden per parameteraspect gematerialiseerd, "
        "niet met een `owl:propertyChainAxiom` op een externe eigenschap.\n\n"
        "De deelklassen ([`csor:Stof`](klassen/Stof.md), [`csor:Stofgroep`](klassen/Stofgroep.md), "
        "[`csor:Organisme`](klassen/Organisme.md), [`csor:Materiaal`](klassen/Materiaal.md), "
        "[`csor:Fenomeen`](klassen/Fenomeen.md), [`csor:FractieOfVorm`](klassen/FractieOfVorm.md), "
        "[`csor:Statistiek`](klassen/Statistiek.md), "
        "[`csor:Referentievoorwaarde`](klassen/Referentievoorwaarde.md)) maken de rol expliciet voor "
        "de instanties die wél passen. Een variabele of soort waardebepaling die in geen deelklasse "
        "past, staat niet op haar plaats.\n"
    )
    regels.append(
        "## Overzicht\n\n```mermaid\nflowchart LR\n"
        "    PA[csor:ParameterAspect] -->|subClassOf| IV[iadopt:Variable]\n"
        "    PA -->|subClassOf| SO[sosa:ObservableProperty]\n"
        "    KWA[csor:KwantificeerbaarAspect] -->|subClassOf| IP[iadopt:Property]\n"
        "    KLA[csor:KwalificeerbaarAspect] -->|subClassOf| IP\n"
        "    V[Stof / Stofgroep / Organisme /<br/>Materiaal / Fenomeen] -->|subClassOf| IE[iadopt:Entity]\n"
        "    T[csor:Testorganisme] -->|subClassOf| IE\n"
        "    F[csor:FractieOfVorm] -->|subClassOf| IC[iadopt:Constraint]\n"
        "    S[csor:Statistiek] -->|subClassOf| ISM[iadopt:StatisticalModifier]\n"
        "```\n"
    )
    return "\n".join(regels)


MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli", "augustus",
           "september", "oktober", "november", "december"]


def lange_datum(d) -> str:
    try:
        v = d.toPython()
        return f"{v.day} {MAANDEN[v.month - 1]} {v.year}"
    except Exception:
        return str(d)


def index_pagina(o: Ontologie) -> str:
    g = o.g
    ont = URIRef(CSOR)
    titel = tekst(g, ont, RDFS.label) or "CSOR-ontologie"
    commentaar = tekst(g, ont, RDFS.comment) or ""
    versie = g.value(ont, OWL.versionInfo)
    gewijzigd = g.value(ont, DCTERMS.modified)
    n_obj = sum(1 for p in o.eigenschappen if o.soort(p) == "ObjectProperty")
    n_dat = sum(1 for p in o.eigenschappen if o.soort(p) == "DatatypeProperty")
    datum = lange_datum(gewijzigd) if gewijzigd else ""
    repo = "https://github.com/milieuinfo/codelijst-csor-ontology"
    return f"""---
hide:
  - navigation
---

<div class="spec-head" markdown>

# {titel}

<p class="spec-status">Werkversie {versie or ''} — {datum}</p>

<dl>
<dt>Namespace</dt>
<dd><code>{CSOR}</code> (prefix <code>csor:</code>)</dd>
<dt>Deze versie</dt>
<dd>{versie or '–'}, laatst gewijzigd {datum or '–'}</dd>
<dt>Downloads</dt>
<dd><a href="downloads/csor.ttl">Turtle</a> · <a href="downloads/csor.nt">N-Triples</a> · <a href="downloads/csor.jsonld">JSON-LD</a></dd>
<dt>Bron</dt>
<dd><a href="{repo}">{repo.removeprefix("https://")}</a></dd>
<dt>Wijzigingen</dt>
<dd><a href="changelog/">Changelog</a></dd>
</dl>

</div>

---

## Samenvatting {{: .no-num }}

{escape(commentaar)}

## Status van dit document {{: .no-num }}

Dit is een werkversie van de CSOR-ontologie. De ontologie wordt iteratief verfijnd: de
`skos:definition` van elke klasse is normatief, en de sorteerpipeline van dit project toetst
elk element van de CSOR-codelijsten aan die definitie, de `skos:scopeNote` en de `skos:example`.
Een definitie aanscherpen verandert dus meteen de toetsing. Wijzigingen staan in de
[changelog](changelog.md).

Deze pagina's worden gegenereerd uit `csor.ttl`. Opmerkingen en voorstellen zijn welkom als
issue in de [GitHub-repository]({repo}/issues).

## Inhoud {{: .no-num }}

<ol class="toc">
<li><a href="model/">Het model</a>: hoe CSOR een observatie opdeelt in variabele, drager, soort waardebepaling en aspect</li>
<li><a href="klassen/">Klassen</a> ({len(o.klassen)})</li>
<li><a href="eigenschappen/">Eigenschappen</a> ({len(o.eigenschappen)}: {n_obj} object, {n_dat} datatype)</li>
<li><a href="diagram/">Klassendiagram</a></li>
<li><a href="iadopt/">Alignering met I-ADOPT en SOSA</a></li>
<li><a href="changelog/">Wijzigingen</a></li>
</ol>

## Namespaces {{: .no-num }}

| Prefix | Namespace |
|---|---|
""" + "\n".join(f"| `{p}` | `{ns}` |" for p, ns in PREFIXEN.items()) + "\n"


# --------------------------------------------------------------------------------------------
# Schrijven
# --------------------------------------------------------------------------------------------

def schrijf(pad: Path, inhoud, geschreven: set):
    pad.parent.mkdir(parents=True, exist_ok=True)
    geschreven.add(pad)
    data = inhoud.encode() if isinstance(inhoud, str) else inhoud
    if pad.exists() and pad.read_bytes() == data:
        return
    pad.write_bytes(data)


def genereer() -> dict:
    o = Ontologie(TTL)
    geschreven: set = set()
    schrijf(DOCS / "index.md", index_pagina(o), geschreven)
    schrijf(DOCS / "diagram.md", diagram_pagina(o), geschreven)
    schrijf(DOCS / "iadopt.md", iadopt_pagina(o), geschreven)
    schrijf(DOCS / "klassen/index.md", klassen_index(o), geschreven)
    schrijf(DOCS / "eigenschappen/index.md", eigenschappen_index(o), geschreven)
    for k in o.klassen:
        schrijf(DOCS / f"klassen/{lokaal(k)}.md", klasse_pagina(o, k), geschreven)
    for p in o.eigenschappen:
        schrijf(DOCS / f"eigenschappen/{lokaal(p)}.md", eigenschap_pagina(o, p), geschreven)
    schrijf(DOCS / "downloads/csor.ttl", TTL.read_bytes(), geschreven)
    schrijf(DOCS / "downloads/csor.nt", o.g.serialize(format="nt"), geschreven)
    schrijf(DOCS / "downloads/csor.jsonld",
            o.g.serialize(format="json-ld", context={k: v for k, v in PREFIXEN.items()}, indent=2),
            geschreven)
    # verouderde gegenereerde bestanden opruimen
    for map_ in GEN_MAPPEN:
        for f in (DOCS / map_).rglob("*"):
            if f.is_file() and f not in geschreven:
                f.unlink()

    groepen = defaultdict(list)
    for k in o.klassen:
        groepen[o.groep(k)].append({o.label(k): f"klassen/{lokaal(k)}.md"})
    nav_klassen = [{"Overzicht": "klassen/index.md"}] + [
        {naam: groepen[naam]}
        for naam in ("Codelijstklassen", "Deelklassen", "Afleidingen en hulpklassen", "Overige klassen")
        if groepen[naam]
    ]
    nav_eig = [{"Overzicht": "eigenschappen/index.md"}] + [
        {titel: [{lokaal(p): f"eigenschappen/{lokaal(p)}.md"}
                 for p in o.eigenschappen if o.soort(p) == soort]}
        for soort, titel in (("ObjectProperty", "Objecteigenschappen"),
                             ("DatatypeProperty", "Datatype-eigenschappen"))
    ]
    return {"klassen": nav_klassen, "eigenschappen": nav_eig}


# --------------------------------------------------------------------------------------------
# MkDocs-hook
# --------------------------------------------------------------------------------------------

def on_config(config, **kwargs):
    nav = genereer()
    config["nav"] = [
        {"Home": "index.md"},
        {"Het model": "model.md"},
        {"Klassen": nav["klassen"]},
        {"Eigenschappen": nav["eigenschappen"]},
        {"Klassendiagram": "diagram.md"},
        {"I-ADOPT en SOSA": "iadopt.md"},
        {"Wijzigingen": "changelog.md"},
    ]
    return config


def on_serve(server, config, builder, **kwargs):
    # pagina's opnieuw opbouwen wanneer csor.ttl wijzigt
    server.watch(str(TTL))
    return server


if __name__ == "__main__":
    genereer()
    print(f"Pagina's gegenereerd in {DOCS}")
