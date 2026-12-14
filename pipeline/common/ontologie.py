"""
ontologie.py — leest csor.ttl en csor-criteria.ttl: klassen met definities, codelijsten en criteria.
"""
from dataclasses import dataclass, field

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import RDF, RDFS, SKOS

from .basis import ROOT, SRT, config, kort


def _tekst(g, s, p):
    waarden = [o for o in g.objects(s, p) if isinstance(o, Literal)]
    nl = [o for o in waarden if o.language in ("nl", None)]
    return " ".join(sorted(str(o) for o in (nl or waarden)))


@dataclass
class Klasse:
    uri: str
    naam: str           # korte naam, bv. Stof of srt:Procedure -> Procedure
    label: str
    definitie: str
    scopenote: str
    voorbeeld: str


@dataclass
class Codelijst:
    schema: str
    toegelaten: list
    kandidaten: list
    taalkundig: bool


@dataclass
class Criterium:
    uri: str
    naam: str
    label: str
    codelijst: str
    doelklasse: str
    sterkte: str        # Hard | Standaard | Signaal
    query: str
    bronnen: list = field(default_factory=list)


class Ontologie:
    def __init__(self):
        cfg = config()
        self.pad_ontologie = ROOT / cfg["ontologie"]
        self.pad_criteria = ROOT / cfg["criteria"]
        self.g = Graph()
        self.g.parse(self.pad_ontologie)
        self.g.parse(self.pad_criteria)
        self.codelijsten = self._codelijsten()
        self.criteria = self._criteria()
        self.klassen = self._klassen()

    def _klassen(self):
        nodig = set()
        for c in self.codelijsten.values():
            nodig |= set(c.toegelaten) | set(c.kandidaten)
        nodig |= {c.doelklasse for c in self.criteria}
        uit = {}
        ontbreekt = []
        for u in sorted(nodig):
            s = URIRef(u)
            k = Klasse(u, kort(u), _tekst(self.g, s, RDFS.label) or kort(u),
                       _tekst(self.g, s, SKOS.definition), _tekst(self.g, s, SKOS.scopeNote),
                       _tekst(self.g, s, SKOS.example))
            if not k.definitie:
                ontbreekt.append(u)
            uit[u] = k
        if ontbreekt:
            raise SystemExit("[ontologie] klassen zonder skos:definition: " + ", ".join(ontbreekt))
        namen = [k.naam for k in uit.values()]
        if len(set(namen)) != len(namen):
            raise SystemExit(f"[ontologie] korte klassennamen niet uniek: {sorted(namen)}")
        return uit

    def _codelijsten(self):
        uit = {}
        for c in self.g.subjects(RDF.type, SRT.Codelijst):
            schema = str(self.g.value(c, SRT.schema))
            uit[schema] = Codelijst(
                schema,
                sorted(str(o) for o in self.g.objects(c, SRT.toegelatenKlasse)),
                sorted(str(o) for o in self.g.objects(c, SRT.kandidaatKlasse)),
                bool(self.g.value(c, SRT.taalkundig).toPython()),
            )
        return uit

    def _criteria(self):
        uit = []
        for c in self.g.subjects(RDF.type, SRT.Criterium):
            cl = self.g.value(c, SRT.codelijst)
            uit.append(Criterium(str(c), kort(c), _tekst(self.g, c, RDFS.label),
                                 str(self.g.value(cl, SRT.schema)),
                                 str(self.g.value(c, SRT.doelklasse)),
                                 kort(self.g.value(c, SRT.sterkte)),
                                 str(self.g.value(c, SRT.query))))
        return sorted(uit, key=lambda c: c.naam)

    def klasnaam(self, uri):
        return self.klassen[uri].naam if uri in self.klassen else kort(uri)

    def uri_van_naam(self, naam):
        for u, k in self.klassen.items():
            if k.naam == naam:
                return u
        raise KeyError(naam)

    def toegelaten(self, schema, klasse_uri):
        return klasse_uri in self.codelijsten[schema].toegelaten
