"""
s04_ijking.py — toetst de modellen aan een handmatig gecureerde ijkset en beslist of hun consensus telt.

PURPOSE
-------
Hoe vaak hebben de modellen gelijk? De consensus van de modellen mag een element pas op de
whitelist of in de tabel 'misplaatst' zetten als ze op gekende gevallen betrouwbaar blijkt.
Deze stap meet dat en legt de uitkomst vast voor s05.

DATA PROVENANCE
----------------
Input: ijkset.csv (per element de verwachte klasse, met herkomst en of een mens ze nagekeken
heeft), de registergraph (s01), output/tussen/indeling_criteria.csv (s02: signalen) en de
modellen via s03 (dezelfde prompt, dezelfde cache). config.yml: llm.modellen,
ijking.min_overeenstemming_consensus, ijking.min_gecontroleerd.

METHODOLOGY
-----------
1. Elk element van de ijkset wordt door elk model beoordeeld met exact de prompt van s03, ook
   als s02 het element al beslist heeft (zo toetsen de duidelijke gevallen de modellen zelf).
   Oordelen komen uit de cache van s03 als ze er zijn. Met alleen_cache=True (run.py
   --zonder-modellen) wordt geen model aangesproken: een oordeel geldt enkel als het in de cache
   staat met precies de huidige systeem- en gebruikersprompt; anders telt het als ontbrekend.
2. Per model: juistheid = aandeel juiste klassen over de beoordeelde elementen.
   Consensus (regel van s03): dekking = aandeel elementen met consensus; precisie = aandeel juiste
   klassen binnen de consensus; doorgelaten fouten = consensus met een verkeerde klasse.
3. Drempel, enkel op de gecontroleerde regels (gecontroleerd = ja):
   - minder dan min_gecontroleerd regels  -> status 'onvoldoende' (consensus telt, gemarkeerd als
     niet geijkt);
   - precisie >= min_overeenstemming_consensus -> 'geslaagd' (consensus telt);
   - anders 'gezakt' (s05 stuurt alle modeloordelen naar review).
   - zonder modellen en zonder één oordeel in de cache met de huidige prompt -> 'verouderd': de
     definities zijn gewijzigd sinds de laatste modelrun. s05 gebruikt de consensus van die run,
     gemarkeerd als 'modellen (verouderd)', tot s03 opnieuw draait.
   De cijfers over de volledige ijkset (ook niet-gecontroleerd) worden ter informatie getoond.

INTERPRETATION
--------------
De ijkset meet of de modellen de afgesproken indeling volgen. 'Lastige' gevallen tonen waar de
definities in csor.ttl tekortschieten; een fout daar is vaak een reden om een definitie of
toelichting aan te scherpen, niet om het model te wisselen. Precisie weegt zwaarder dan dekking:
een element zonder consensus gaat naar review, een doorgelaten fout belandt ongemerkt op een lijst.

OUTPUTS
-------
output/ijking.csv            per element: verwacht, per model, consensus, juist
output/ijking_verwarring.csv verwachte klasse x consensusklasse (aantallen)
output/tussen/ijking.json    samenvatting en status (gelezen door s05)
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s03_taalkundig as s03  # noqa: E402
from common.basis import CACHE, INTERIM, OUTPUT, ROOT, config, lees_csv, natkey, schrijf_csv  # noqa: E402
from common.ontologie import Ontologie  # noqa: E402

IJKSET = ROOT / "ijkset.csv"


def lees_ijkset(ont):
    rijen = lees_csv(IJKSET)
    fouten = []
    namen = {k.naam for k in ont.klassen.values()}
    for r in rijen:
        if r["verwacht"] not in namen:
            fouten.append(f"{r['notatie']}: onbekende klasse '{r['verwacht']}'")
        elif ont.uri_van_naam(r["verwacht"]) not in ont.codelijsten[r["schema"]].kandidaten:
            fouten.append(f"{r['notatie']}: '{r['verwacht']}' is geen kandidaatklasse voor {r['schema']}")
        if r["gecontroleerd"] not in ("ja", "nee"):
            fouten.append(f"{r['notatie']}: gecontroleerd moet ja of nee zijn")
    if len({r["uri"] for r in rijen}) != len(rijen):
        fouten.append("dubbele uri's")
    if fouten:
        raise SystemExit("[s04] fouten in ijkset.csv:\n" + "\n".join(fouten))
    return rijen


def cache_index(model):
    """uri -> [(prompt, antwoord)] uit cache/llm/<model>/, één keer ingelezen."""
    index = {}
    for pad in sorted((CACHE / "llm" / model).glob("*.json")):
        d = json.loads(pad.read_text(encoding="utf-8"))
        index.setdefault(d.get("uri"), []).append((d["verzoek"].get("prompt", ""), d["antwoord"]))
    return index


def uit_cache(index, systeem, gebruiker, uri):
    """Een gecacht oordeel voor exact deze prompt, zonder de server aan te spreken."""
    for prompt, antwoord in index.get(uri, []):
        if systeem.strip() in prompt and gebruiker.strip() in prompt:   # templates strippen witruimte
            return antwoord
    return None


def cijfers(rijen, modellen):
    n = len(rijen)
    uit = {"n": n, "modellen": {}}
    for m in modellen:
        beoordeeld = [r for r in rijen if r[f"klasse_{m}"]]
        juist = sum(r[f"klasse_{m}"] == r["verwacht"] for r in beoordeeld)
        uit["modellen"][m] = {"beoordeeld": len(beoordeeld), "juist": juist,
                              "juistheid": round(juist / len(beoordeeld), 3) if beoordeeld else None}
    cons = [r for r in rijen if r["consensus"] == "ja"]
    juist = sum(r["klasse"] == r["verwacht"] for r in cons)
    uit["consensus"] = {"aantal": len(cons), "dekking": round(len(cons) / n, 3) if n else None,
                        "juist": juist, "precisie": round(juist / len(cons), 3) if cons else None,
                        "doorgelaten_fouten": len(cons) - juist}
    return uit


def main(g=None, ont=None, alleen_cache=False, modellen=None):
    cfg = config()
    llm, ijk = cfg["llm"], cfg["ijking"]
    modellen = modellen or llm.get("modellen") or []
    if not modellen:
        print("[s04] geen modellen in config.yml: overgeslagen")
        return
    if g is None:
        import s01_bron
        g, _ = s01_bron.laad_register()
    ont = ont or Ontologie()
    ijkset = lees_ijkset(ont)
    signalen = {r["uri"]: r for r in lees_csv(INTERIM / "indeling_criteria.csv")}

    ijkset.sort(key=lambda r: (r["schema"], natkey(r["notatie"])))
    systemen = {s: s03.systeembericht(ont, s) for s in sorted({r["schema"] for r in ijkset})}
    schemas_json = {s: s03.antwoordschema(ont, s) for s in systemen}

    oordelen = {r["uri"]: {} for r in ijkset}
    for m in modellen:
        nieuw = 0
        index = cache_index(m) if alleen_cache else None
        for r in ijkset:
            ctx = dict(signalen.get(r["uri"], {}), **{k: r[k] for k in ("uri", "notatie", "label", "schema")})
            ctx.setdefault("signalen", "")
            gebruiker = s03.gebruikersbericht(g, ctx)
            if alleen_cache:
                a = uit_cache(index, systemen[r["schema"]], gebruiker, r["uri"])
            else:
                body = s03.verzoek(m, systemen[r["schema"]], gebruiker, schemas_json[r["schema"]], llm)
                a, cached = s03.oordeel(body, llm, r["uri"])
                nieuw += not cached
            oordelen[r["uri"]][m] = a if a and not a.get("fout") else None
        print(f"[s04] {m}: {sum(1 for o in oordelen.values() if o[m])}/{len(ijkset)} beoordeeld"
              + ("" if alleen_cache else f" ({nieuw} nieuw)"))

    rijen = []
    for r in ijkset:
        per = {m: o for m, o in oordelen[r["uri"]].items() if o}
        if len(per) == len(modellen):
            c, k, z, mot = s03.consensus(per, modellen)
        else:
            c, k, z, mot = "nee", "", "", "niet door alle modellen beoordeeld"
        rij = {"uri": r["uri"], "notatie": r["notatie"], "label": r["label"], "schema": r["schema"],
               "verwacht": r["verwacht"], "soort": r["soort"], "gecontroleerd": r["gecontroleerd"],
               "consensus": c, "klasse": k if c == "ja" else "", "zekerheid": z,
               "juist": ("ja" if k == r["verwacht"] else "nee") if c == "ja" else "",
               "motivering": mot}
        for m in modellen:
            rij[f"klasse_{m}"] = (oordelen[r["uri"]][m] or {}).get("klasse", "")
        rijen.append(rij)

    alles = cijfers(rijen, modellen)
    gecontroleerd = cijfers([r for r in rijen if r["gecontroleerd"] == "ja"], modellen)
    drempel, minimum = ijk["min_overeenstemming_consensus"], ijk.get("min_gecontroleerd", 30)
    p = gecontroleerd["consensus"]["precisie"]
    if gecontroleerd["n"] < minimum:
        status = "onvoldoende"
    elif p is None and alleen_cache:
        # geen enkel oordeel in de cache met de huidige prompt: de definities zijn gewijzigd sinds de
        # laatste modelrun; niet gezakt, maar niet te toetsen tot de modellen opnieuw draaien
        status = "verouderd"
    elif p is not None and p >= drempel:
        status = "geslaagd"
    else:
        status = "gezakt"
    samenvatting = {"status": status, "drempel_precisie": drempel, "min_gecontroleerd": minimum,
                    "alleen_cache": alleen_cache, "gecontroleerd": gecontroleerd, "alles": alles,
                    "per_soort": {s: cijfers([r for r in rijen if r["soort"] == s], modellen)["consensus"]
                                  for s in sorted({r["soort"] for r in rijen})}}

    # Columns: uri/notatie/label/schema = element; verwacht = klasse volgens ijkset.csv; soort =
    # duidelijk | lastig; gecontroleerd = ja/nee (telt voor de drempel); consensus = ja/nee (regel
    # van s03); klasse = consensusklasse (leeg zonder consensus); zekerheid = laagste zekerheid;
    # juist = ja/nee bij consensus, leeg zonder; klasse_<model> = keuze per model (leeg = geen
    # oordeel); motivering = motiveringen van de modellen.
    schrijf_csv(OUTPUT / "ijking.csv", rijen,
                ["uri", "notatie", "label", "schema", "verwacht", "soort", "gecontroleerd", "consensus",
                 "klasse", "zekerheid", "juist"] + [f"klasse_{m}" for m in modellen] + ["motivering"])
    verw = Counter((r["verwacht"], r["klasse"] or "(geen consensus)") for r in rijen)
    # Columns: verwacht = klasse volgens de ijkset; consensus = consensusklasse of '(geen consensus)';
    # aantal = aantal elementen.
    schrijf_csv(OUTPUT / "ijking_verwarring.csv",
                [{"verwacht": v, "consensus": c, "aantal": n} for (v, c), n in verw.items()],
                ["verwacht", "consensus", "aantal"])
    (INTERIM / "ijking.json").write_text(json.dumps(samenvatting, indent=1, ensure_ascii=False) + "\n",
                                         encoding="utf-8")

    def regel(naam, c):
        k = c["consensus"]
        return (f"      {naam:14s} n {c['n']:3d}  consensus {k['aantal']:3d} (dekking {k['dekking']}), "
                f"precisie {k['precisie']}, doorgelaten fouten {k['doorgelaten_fouten']}")
    print(f"[s04] ijking: status {status} (drempel precisie {drempel}, minimaal {minimum} gecontroleerd)")
    print(regel("gecontroleerd", gecontroleerd))
    print(regel("alles", alles))
    for m, c in alles["modellen"].items():
        print(f"      {m:30s} juistheid {c['juistheid']} ({c['juist']}/{c['beoordeeld']})")
    fout = [r for r in rijen if r["juist"] == "nee"]
    for r in fout[:15]:
        print(f"      fout: {r['notatie']} '{r['label'][:40]}' verwacht {r['verwacht']}, consensus {r['klasse']}")
    return samenvatting


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--alleen-cache", action="store_true", help="geen modellen aanspreken")
    ap.add_argument("--model", action="append")
    a = ap.parse_args()
    main(alleen_cache=a.alleen_cache, modellen=a.model)
