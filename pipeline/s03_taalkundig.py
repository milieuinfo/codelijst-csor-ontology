"""
s03_taalkundig.py — laat de lokale modellen de onbesliste elementen indelen, en bepaalt de consensus.

PURPOSE
-------
Welke klasse is een element dat geen deterministisch criterium raakt? Twee lokale taalmodellen
lezen het label en de context van het element naast de definities uit csor.ttl en kiezen een klasse.
Een oordeel telt alleen als beide modellen dezelfde klasse kiezen en geen van beide onzeker is.

DATA PROVENANCE
----------------
Input: output/tussen/indeling_criteria.csv (s02: uitkomst 'onbeslist'), de registergraph (s01),
de definities, toelichtingen en voorbeelden van de kandidaatklassen (csor.ttl, csor-criteria.ttl),
pipeline/prompts/taalkundig_systeem.md, en config.yml (llm: endpoint, modellen, temperature, seed).
Modellen: via llama-swap op het endpoint, één model tegelijk geladen.

METHODOLOGY
-----------
1. Prompt per element:
   - systeembericht = sjabloon + per kandidaatklasse: naam, label, skos:definition, skos:scopeNote
     ('Niet: ...') en skos:example. Het is gelijk voor alle elementen van een codelijst; de elementen
     worden per codelijst na elkaar aangeboden, zodat llama.cpp dat deel uit zijn cache haalt;
   - gebruikersbericht = het element: label, eigen eigenschappen (literals en gelabelde verwijzingen),
     gebruik in het register (inkomende verwijzingen per predicaat: aantal + tot 5 voorbeelden) en de
     signalen uit s02.
2. Uitvoer afgedwongen met een JSON-schema (llama.cpp-grammatica): motivering (eerst, zodat het
   model redeneert vóór het kiest), klasse (enum van de kandidaatklassen) en zekerheid
   (hoog/middel/laag). temperature en seed uit config.yml.
   Route: llama-swap /upstream/<model>/apply-template (chat-template van het model toepassen)
   en daarna /upstream/<model>/completion met json_schema. Niet via /v1/chat/completions: daar
   past llama.cpp de grammatica bij sommige chat-templates (Muse Glimmer) pas toe na een
   denkfase die het model niet afsluit, met lege of ongeldige uitvoer als gevolg.
3. Cache: cache/llm/<model>/<sha256>.json, sleutel = hash van (model, berichten, schema, parameters).
   Een gewijzigde definitie wijzigt het systeembericht, en dus de sleutel: enkel de betrokken
   elementen worden opnieuw beoordeeld. Een onderbroken run hervat vanzelf.
4. Eerst alle elementen met model 1, dan met model 2 (geen heen-en-weer laden in llama-swap).
5. Consensus: alle modellen kiezen dezelfde klasse en geen enkel model zegt 'laag'. Zekerheid van
   de consensus = de laagste van de modellen. Anders: geen consensus (naar review in s05).

INTERPRETATION
--------------
Een consensus is geen waarheid: s04 (ijking) toetst de modellen aan een handmatig gecureerde set.
Een fout (time-out, ongeldige JSON) telt als geen oordeel; het element gaat naar review.
'motivering' bevat beide motiveringen, zodat de review ze naast elkaar ziet.

OUTPUTS
-------
output/tussen/llm_oordelen.csv   per element en model
output/tussen/llm_consensus.csv  per element (gelezen door s05)

Gebruik apart (test op een deel):
  .venv/bin/python pipeline/s03_taalkundig.py --limiet 10 [--schema variabele] [--model qwen4-35b-a3b-direct]
  .venv/bin/python pipeline/s03_taalkundig.py --element V_785 --element V_1957
Let op: een deelrun overschrijft llm_oordelen.csv en llm_consensus.csv met enkel dat deel; draai
daarna de volledige s03 (die haalt alles wat al beoordeeld is uit de cache).
"""
import argparse
import hashlib
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import requests
from rdflib import Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, SKOS

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common.basis import CACHE, INTERIM, ROOT, config, kort, lees_csv, natkey, schrijf_csv  # noqa: E402
from common.ontologie import Ontologie  # noqa: E402

SJABLOON = Path(__file__).resolve().parent / "prompts" / "taalkundig_systeem.md"
ZEKERHEID = ["laag", "middel", "hoog"]
# Predicaten die geen informatie over de betekenis geven (beheer en schemastructuur).
OVERSLAAN = {SKOS.inScheme, SKOS.topConceptOf, SKOS.hasTopConcept, OWL.deprecated}
MAX_VOORBEELDEN = 5
CSOR = Namespace("https://data.omgeving.vlaanderen.be/ns/csor#")
# Onderdelen van een parameteraspect, in de volgorde waarin ze getoond worden.
ONDERDELEN = [("variabele", CSOR.heeftVariabele), ("drager", CSOR.heeftDrager),
              ("soort waardebepaling", CSOR.heeftSoortWaardebepaling)]
MAX_LITERAAL = 300


# ---------------------------------------------------------------- prompt

def systeembericht(ont, schema):
    cl = ont.codelijsten[schema]
    blokken = []
    for u in sorted(cl.kandidaten, key=lambda u: ont.klassen[u].naam):
        k = ont.klassen[u]
        regels = [f"### {k.naam}" + (f" ({k.label})" if k.label and k.label != k.naam else ""),
                  f"Definitie: {k.definitie}"]
        if k.scopenote:
            regels.append(f"Toelichting (wat er niet onder valt, grensgevallen): {k.scopenote}")
        if k.voorbeeld:
            regels.append(f"Voorbeelden: {k.voorbeeld}")
        blokken.append("\n".join(regels))
    toegelaten = ", ".join(ont.klasnaam(u) for u in cl.toegelaten)
    return (SJABLOON.read_text(encoding="utf-8")
            .replace("{codelijst}", schema)
            .replace("{toegelaten}", toegelaten)
            .replace("{klassen}", "\n\n".join(blokken)))


def lbl(g, x):
    if isinstance(x, Literal):
        s = str(x)
        return s if len(s) <= MAX_LITERAAL else s[:MAX_LITERAAL] + "…"
    labels = sorted(str(o) for o in g.objects(x, SKOS.prefLabel))
    return f"{kort(x)} '{labels[0]}'" if labels else kort(x)


def context(g, uri):
    """Eigen eigenschappen en gebruik van een element, als tekstregels (deterministisch gesorteerd)."""
    s = URIRef(uri)
    eigen = defaultdict(set)
    for p, o in g.predicate_objects(s):
        if p in OVERSLAAN or (p == RDF.type and o == SKOS.Concept):
            continue
        eigen[kort(p)].add(lbl(g, o) if not (p == RDF.type) else kort(o))
    regels = ["Eigenschappen:"]
    for p in sorted(eigen):
        waarden = sorted(eigen[p], key=natkey)
        meer = f" (+{len(waarden) - 10} meer)" if len(waarden) > 10 else ""
        regels.append(f"- {p}: " + "; ".join(waarden[:10]) + meer)

    inkomend = defaultdict(set)
    for x, p in g.subject_predicates(s):
        if p in OVERSLAAN:
            continue
        inkomend[kort(p)].add(x)
    if inkomend:
        regels.append("Gebruik in het register (wie verwijst naar dit element):")
        for p in sorted(inkomend):
            xs = sorted(inkomend[p], key=lambda x: natkey(kort(x)))
            vb = "; ".join(lbl(g, x) for x in xs[:MAX_VOORBEELDEN])
            regels.append(f"- {len(xs)}× via {p}, bv. {vb}")
    else:
        regels.append("Gebruik in het register: geen verwijzingen.")
    regels += parameteraspecten(g, s)
    return "\n".join(regels)


def parameteraspecten(g, s):
    """De parameteraspecten waarin het element voorkomt, ontleed in hun onderdelen.

    Werkwijze (2026-12-14): vertrek van het parameteraspect, wat er als geheel gemeten wordt, en
    bepaal van daaruit welk onderdeel het element is. Een element is een onderdeel van een
    parameteraspect als aspect (heeftAspect) of via zijn parameter (heeftVariabele, heeftDrager,
    heeftSoortWaardebepaling)."""
    pas = set(g.subjects(CSOR.heeftAspect, s))
    for _, p in ONDERDELEN:
        for par in g.subjects(p, s):
            pas |= set(g.subjects(CSOR.heeftParameter, par))
    if not pas:
        return []
    xs = sorted(pas, key=lambda x: natkey(kort(x)))
    regels = [f"Parameteraspecten waarin dit element voorkomt ({len(xs)}), ontleed:"]
    for x in xs[:MAX_VOORBEELDEN]:
        delen = []
        for par in sorted(g.objects(x, CSOR.heeftParameter)):
            for naam, p in ONDERDELEN:
                for o in sorted(g.objects(par, p)):
                    delen.append(f"{naam} {lbl(g, o)}")
        for o in sorted(g.objects(x, CSOR.heeftAspect)):
            delen.append(f"aspect {lbl(g, o)}")
        regels.append(f"- {lbl(g, x)} = " + " + ".join(delen))
    return regels


def gebruikersbericht(g, rij):
    tekst = [f"Element: {rij['notatie']} '{rij['label']}' (codelijst {rij['schema']})", context(g, rij["uri"])]
    if rij.get("signalen"):
        tekst.append(f"Signalen uit de deterministische criteria: {rij['signalen']}")
    tekst.append("Welke klasse is dit element?")
    return "\n\n".join(tekst)


def antwoordschema(ont, schema):
    namen = sorted(ont.klassen[u].naam for u in ont.codelijsten[schema].kandidaten)
    return {"type": "object",
            "properties": {"motivering": {"type": "string", "minLength": 10, "maxLength": 600},
                           "klasse": {"type": "string", "enum": namen},
                           "zekerheid": {"type": "string", "enum": ["hoog", "middel", "laag"]}},
            "required": ["motivering", "klasse", "zekerheid"], "additionalProperties": False}


# ---------------------------------------------------------------- model

def server(llm):
    """Basis-URL van llama-swap (endpoint zonder /v1)."""
    return llm["endpoint"].rstrip("/").removesuffix("/v1")


def post(llm, model, pad, body):
    r = requests.post(f"{server(llm)}/upstream/{model}{pad}", json=body, timeout=llm["timeout_s"])
    r.raise_for_status()
    return r.json()


_templates = {}


def verzoek(model, systeem, gebruiker, schema, llm):
    """Het /completion-verzoek: prompt met de chat-template van het model, en het JSON-schema."""
    berichten = [{"role": "system", "content": systeem}, {"role": "user", "content": gebruiker}]
    sleutel_t = (model, hashlib.sha256(json.dumps(berichten).encode()).hexdigest())
    if sleutel_t not in _templates:
        _templates.clear()
        _templates[sleutel_t] = post(llm, model, "/apply-template", {"messages": berichten})["prompt"]
    return {"model": model, "prompt": _templates[sleutel_t], "json_schema": schema,
            "temperature": llm["temperature"], "seed": llm["seed"], "n_predict": 400, "cache_prompt": True}


def sleutel(body):
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def oordeel(body, llm, uri):
    """Geeft (antwoord-dict, uit_cache). Antwoord bevat klasse/zekerheid/motivering of fout."""
    k = sleutel(body)
    pad = CACHE / "llm" / body["model"] / f"{k}.json"
    if pad.exists():
        return json.loads(pad.read_text(encoding="utf-8"))["antwoord"], True
    antwoord = None
    for poging in (1, 2):
        try:
            res = post(llm, body["model"], "/completion", {k: v for k, v in body.items() if k != "model"})
            inhoud = json.loads(res["content"])
            antwoord = {"klasse": inhoud["klasse"], "zekerheid": inhoud["zekerheid"],
                        "motivering": " ".join(inhoud["motivering"].split()), "fout": "",
                        "tokens": res.get("tokens_predicted", "")}
            break
        except (requests.RequestException, ValueError, KeyError, TypeError) as e:
            antwoord = {"klasse": "", "zekerheid": "", "motivering": "", "fout": f"{type(e).__name__}: {e}"[:300],
                        "tokens": ""}
            if poging == 1:
                time.sleep(2)
    if not antwoord["fout"]:   # fouten niet cachen: volgende run probeert opnieuw
        pad.parent.mkdir(parents=True, exist_ok=True)
        pad.write_text(json.dumps({"uri": uri, "sleutel": k, "verzoek": body, "antwoord": antwoord},
                                  ensure_ascii=False, indent=1), encoding="utf-8")
    return antwoord, False


# ---------------------------------------------------------------- consensus

def consensus(per_model, modellen):
    oordelen = [per_model.get(m) for m in modellen]
    geldig = [o for o in oordelen if o and not o["fout"]]
    motivering = " | ".join(f"{m}: {o['klasse'] or 'fout'} ({o['zekerheid'] or '-'}) {o['motivering'] or o['fout']}"
                            for m, o in zip(modellen, oordelen) if o)
    klassen = {o["klasse"] for o in geldig}
    if len(geldig) == len(modellen) and len(klassen) == 1 and all(o["zekerheid"] != "laag" for o in geldig):
        z = min((o["zekerheid"] for o in geldig), key=ZEKERHEID.index)
        return "ja", klassen.pop(), z, motivering
    return "nee", "|".join(sorted(klassen)), "", motivering


# ---------------------------------------------------------------- hoofdprogramma

def main(g=None, ont=None, limiet=None, schemas=None, modellen=None, elementen=None):
    llm = config()["llm"]
    modellen = modellen or llm.get("modellen") or []
    if not modellen:
        print("[s03] geen modellen in config.yml (llm.modellen): overgeslagen")
        return
    if g is None:
        import s01_bron
        g, _ = s01_bron.laad_register()
    ont = ont or Ontologie()

    rijen = [r for r in lees_csv(INTERIM / "indeling_criteria.csv") if r["uitkomst"] == "onbeslist"]
    if schemas:
        rijen = [r for r in rijen if r["schema"] in schemas]
    if elementen:
        rijen = [r for r in rijen if r["notatie"] in elementen]
    rijen.sort(key=lambda r: (r["schema"], natkey(r["notatie"])))
    if limiet:   # per codelijst de eerste n, zodat een test elke codelijst raakt
        teller = Counter()
        rijen = [r for r in rijen if teller.update([r["schema"]]) or teller[r["schema"]] <= limiet]

    systemen = {s: systeembericht(ont, s) for s in sorted({r["schema"] for r in rijen})}
    schemas_json = {s: antwoordschema(ont, s) for s in systemen}

    resultaten = defaultdict(dict)   # uri -> model -> antwoord
    oordeelrijen = []
    for model in modellen:
        t0, nieuw, n_cache = time.time(), 0, 0
        for i, r in enumerate(rijen, 1):
            body = verzoek(model, systemen[r["schema"]], gebruikersbericht(g, r), schemas_json[r["schema"]], llm)
            a, uit_cache = oordeel(body, llm, r["uri"])
            n_cache += uit_cache
            nieuw += not uit_cache
            resultaten[r["uri"]][model] = a
            oordeelrijen.append({"uri": r["uri"], "model": model, "notatie": r["notatie"], "label": r["label"],
                                 "schema": r["schema"], "klasse": a["klasse"], "zekerheid": a["zekerheid"],
                                 "motivering": a["motivering"], "fout": a["fout"], "sleutel": sleutel(body)[:16]})
            if not uit_cache and (nieuw % 10 == 0 or i == len(rijen)):
                per = (time.time() - t0) / nieuw
                rest = sum(1 for _ in rijen[i:]) * per
                print(f"[s03] {model}: {i}/{len(rijen)} ({n_cache} uit cache), "
                      f"{per:.1f} s/element, nog ~{rest / 60:.0f} min", flush=True)
        print(f"[s03] {model}: {len(rijen)} elementen, {nieuw} nieuw beoordeeld, {n_cache} uit cache, "
              f"{sum(1 for r in oordeelrijen if r['model'] == model and r['fout'])} fouten, "
              f"{time.time() - t0:.0f} s")

    cons = []
    for r in rijen:
        c, k, z, m = consensus(resultaten[r["uri"]], modellen)
        rij = {"uri": r["uri"], "notatie": r["notatie"], "label": r["label"], "schema": r["schema"],
               "consensus": c, "klasse": k, "zekerheid": z, "motivering": m}
        for model in modellen:
            rij[f"klasse_{model}"] = resultaten[r["uri"]][model]["klasse"]
        cons.append(rij)

    # Columns: uri = element; model = modelnaam in llama-swap; notatie/label/schema = element;
    # klasse = gekozen klasse (korte naam, leeg bij fout); zekerheid = hoog/middel/laag;
    # motivering = uitleg van het model; fout = foutmelding (leeg = geldig antwoord);
    # sleutel = eerste 16 tekens van de cachesleutel (verandert als de prompt verandert).
    schrijf_csv(INTERIM / "llm_oordelen.csv", oordeelrijen,
                ["uri", "model", "notatie", "label", "schema", "klasse", "zekerheid", "motivering", "fout", "sleutel"])
    # Columns: uri/notatie/label/schema = element; consensus = ja (alle modellen zelfde klasse, geen
    # 'laag') of nee; klasse = de consensusklasse (bij nee: de gekozen klassen met |); zekerheid =
    # laagste zekerheid bij consensus; motivering = de motivering per model; klasse_<model> = keuze
    # per model.
    schrijf_csv(INTERIM / "llm_consensus.csv", cons,
                ["uri", "notatie", "label", "schema", "consensus", "klasse", "zekerheid"]
                + [f"klasse_{m}" for m in modellen] + ["motivering"])

    tel = Counter((r["schema"], r["consensus"]) for r in cons)
    print(f"[s03] {len(cons)} elementen: consensus {sum(r['consensus'] == 'ja' for r in cons)}, "
          f"geen consensus {sum(r['consensus'] == 'nee' for r in cons)}")
    for s in sorted({r["schema"] for r in cons}):
        klassen = Counter(r["klasse"] for r in cons if r["schema"] == s and r["consensus"] == "ja")
        print(f"      {s:24s} ja {tel[(s, 'ja')]:4d}, nee {tel[(s, 'nee')]:4d}   "
              + ", ".join(f"{k} {n}" for k, n in sorted(klassen.items(), key=lambda x: (-x[1], x[0]))))
    if len(modellen) == 2:
        a, b = modellen
        eens = sum(1 for r in cons if r[f"klasse_{a}"] and r[f"klasse_{a}"] == r[f"klasse_{b}"])
        print(f"      overeenstemming {a} / {b}: {eens}/{len(cons)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limiet", type=int, help="per codelijst enkel de eerste n onbesliste elementen")
    ap.add_argument("--schema", action="append", help="enkel deze codelijst(en)")
    ap.add_argument("--model", action="append", help="modellen (standaard: config.yml llm.modellen)")
    ap.add_argument("--element", action="append", help="enkel deze elementen (notatie, bv. V_785)")
    a = ap.parse_args()
    main(limiet=a.limiet, schemas=a.schema, modellen=a.model, elementen=a.element)
