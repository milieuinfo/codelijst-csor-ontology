"""
run.py — draait de sorteerpipeline: s01 bron -> s02 criteria -> s03 taalkundig -> s04 ijking
-> s05 samenvoegen -> s06 doorrekenen (-> s07 publiceren enkel met --publiceer).

Gebruik:
  .venv/bin/python pipeline/run.py                 # volledige sortering, zonder publicatie
  .venv/bin/python pipeline/run.py --tot s02       # stop na een stap
  .venv/bin/python pipeline/run.py --zonder-modellen  # s03 overslaan, s04 enkel uit de cache
"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common.ontologie import Ontologie  # noqa: E402

STAPPEN = ["s01", "s02", "s03", "s04", "s05", "s06", "s07", "s08"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tot", choices=STAPPEN, default="s06")
    ap.add_argument("--zonder-modellen", action="store_true")
    ap.add_argument("--publiceer", action="store_true", help="s07: schrijf de gefilterde SKOS naar de repo's")
    a = ap.parse_args()
    tot = "s07" if a.publiceer else a.tot
    doen = STAPPEN[: STAPPEN.index(tot) + 1]

    t0 = time.time()
    import s01_bron
    g, _ = s01_bron.main()
    ont = Ontologie()
    if "s02" in doen:
        import s02_criteria
        s02_criteria.main(g, ont)
    if "s03" in doen and not a.zonder_modellen:
        import s03_taalkundig
        s03_taalkundig.main(g, ont)
    if "s04" in doen:
        # Zonder modellen: ijking enkel uit de cache (geen modelaanroepen).
        import s04_ijking
        s04_ijking.main(g, ont, alleen_cache=a.zonder_modellen)
    if "s05" in doen:
        import s05_samenvoegen
        s05_samenvoegen.main(ont)
    if "s06" in doen:
        import s06_doorrekenen
        s06_doorrekenen.main(g)
    if "s07" in doen and a.publiceer:
        import s07_publiceren
        s07_publiceren.main(g)
    print(f"[run] klaar in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
