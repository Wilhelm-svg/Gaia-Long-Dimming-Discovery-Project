"""Trial #54b: vet the BH/NS candidates of the astrometric triage (#54, results/astro_triage.csv).

Pre-registered cuts (docs/trial_log.md #54b), chosen before looking at individual objects:
 1. Main-sequence check on the colour-magnitude diagram: M_G > 4 (BP-RP) - 1.5, i.e. no more than ~2 mag above
    the main sequence. Removes reddened giants (a red clump star reddened by E(BP-RP) = 1.3 lands at BP-RP 2.5,
    M_G 3.1, far above this line), for which a main-sequence companion of mass M2 > M1 would not outshine
    the primary, so the triage argument does not apply.
 2. Period < 1500 d (0.75 of the ~2000-d DR4 baseline): orbits near or beyond the baseline are poorly
    constrained and gave spurious massive companions in DR3 (El-Badry+2024 on DR3 BH candidates).
 3. Novelty: source_ids printed in the DR4 papers on BHs and astrometric binaries (arXiv HTML), SIMBAD (3"),
    ADS full text.
Output: results/astro_vet.csv. Usage: python src/astro_vet.py
"""
import re
import time

import numpy as np
import pandas as pd
import requests

from cc_vet import simbad
from tap import RESULTS, save_csv

PAPERS = ["2612.04279", "2612.04307", "2612.04623", "2612.06390", "2612.02782", "2612.06171", "2611.36976", "2612.02630",
          "2612.06217", "2612.04725", "2612.04724"]


def paper_ids():
    ids = {}
    for p in PAPERS:
        for url in (f"https://arxiv.org/html/{p}", f"https://arxiv.org/abs/{p}"):
            try:
                r = requests.get(url, timeout=120)
                if r.status_code == 200 and len(r.text) > 20000:
                    found = set(re.findall(r"(?<!\d)(\d{17,19})(?!\d)", r.text))
                    for s in found:
                        ids.setdefault(int(s), []).append(p)
                    print(f"  {p}: {len(r.text) // 1000} kB from {url}, {len(found)} ids", flush=True)
                    break
            except Exception as e:
                print(f"  {p}: ERROR {str(e)[:80]}", flush=True)
        time.sleep(3)
    return ids


def main():
    t = pd.read_csv(RESULTS / "astro_triage.csv", dtype={"source_id": "int64"})
    t = t[t.cls.isin(["BH_CANDIDATE", "NS_CANDIDATE"])].copy()
    t["ms_cmd"] = t.abs_g > 4 * t.bp_rp - 1.5
    t["p_ok"] = t.period < 1500
    print(t.groupby("cls")[["ms_cmd", "p_ok"]].agg(["sum", "count"]).to_string())
    ids = paper_ids()
    print(f"{len(ids)} distinct Gaia-like ids in {len(PAPERS)} papers")
    t["in_papers"] = t.source_id.map(lambda s: ",".join(ids.get(int(s), [])))
    c = t[t.ms_cmd & t.p_ok].copy()
    print(f"clean (MS-like and P < 1500 d): {len(c)} ({(c.cls == 'BH_CANDIDATE').sum()} BH, {(c.cls == 'NS_CANDIDATE').sum()} NS)")
    s = simbad(c)
    c = c.merge(s, on="source_id", how="left") if s is not None else c.assign(simbad_id="ERROR")
    save_csv(c, RESULTS / "astro_vet.csv")
    pd.set_option("display.width", 260)
    cols = ["source_id", "cls", "period", "eccentricity", "significance", "parallax", "gmag", "abs_g", "bp_rp", "m1_used", "M2_dark",
            "m2_dpac", "in_papers", "simbad_id", "simbad_otype", "simbad_nbref"]
    print(c.sort_values("M2_dark", ascending=False)[cols].head(80).round(2).to_string(index=False))
    print("controls in papers:", {k: ids.get(v, []) for k, v in
                                  {"BH1": 4373465352415301632, "BH2": 5870569352746779008, "BH3": 4318465066420528000}.items()})
    print("DONE")


if __name__ == "__main__":
    main()
