"""
basis.py — gedeelde paden, namespaces en hulpfuncties voor de sorteerpipeline.
"""
import csv
import re
from pathlib import Path

import yaml
from rdflib import Namespace
from rdflib.namespace import OWL, RDF, RDFS, SKOS

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "output"
INTERIM = OUTPUT / "tussen"
CACHE = ROOT / "cache"

CSOR = Namespace("https://data.omgeving.vlaanderen.be/ns/csor#")
SRT = Namespace("https://data.omgeving.vlaanderen.be/ns/csor-sortering#")
CS = "https://data.omgeving.vlaanderen.be/id/conceptscheme/csor/"
CONCEPT = "https://data.omgeving.vlaanderen.be/id/concept/csor/"

PREFIXES = f"""PREFIX csor: <{CSOR}>
PREFIX srt:  <{SRT}>
PREFIX skos: <{SKOS}>
PREFIX owl:  <{OWL}>
PREFIX rdf:  <{RDF}>
PREFIX rdfs: <{RDFS}>
"""


def config():
    return yaml.safe_load(open(ROOT / "config.yml", encoding="utf-8"))


def kort(uri):
    """Laatste padsegment of fragment van een URI (V_13, csor#Stof -> Stof)."""
    s = str(uri)
    return re.split(r"[/#]", s.rstrip("/"))[-1]


def schema_van(uri):
    """Naam van het conceptschema uit een conceptschema-URI."""
    s = str(uri)
    return s[len(CS):] if s.startswith(CS) else None


def natkey(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", str(s))]


def schrijf_csv(pad, rijen, velden):
    """Schrijft rijen (dicts) deterministisch: natuurlijk gesorteerd op de eerste kolom."""
    pad.parent.mkdir(parents=True, exist_ok=True)
    rijen = sorted(rijen, key=lambda r: (natkey(r[velden[0]]),) + tuple(str(r.get(v, "")) for v in velden[1:]))
    with open(pad, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=velden, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rijen)


def lees_csv(pad):
    with open(pad, encoding="utf-8") as f:
        return list(csv.DictReader(l for l in f if not l.startswith("#")))
