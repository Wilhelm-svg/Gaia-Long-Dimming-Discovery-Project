"""Trial #64c / #67b: can a luminous companion (a single main-sequence star, or an inner twin MS pair) reproduce
the photocentre orbit? Astrometric argument of #57 (Shahaf+2019/2023; triple_test.r_pred), the part of #57 that
passed its baseline (0 false exclusions on 38 luminous binaries). No RVs used. Extinction: full S&F dust column
(largest extinction = brightest primary = hardest to exclude). Robust: alpha lowered by 2 sigma.

#64c (pop wd): twin only, all #64 survivors.
#67b (pop giants / massive, pre-registered in the trial log): for evolved primaries a faint MS companion leaves
|K|/K_pred ~ 1, so the RV test alone cannot say "dark"; the claim needs SINGLE_EXCLUDED and TWIN_EXCLUDED.
Only rows with M2_dark >= 1.3 m1 are tested (below that no MS companion can be excluded). Control: survivors with
DPAC flux ratio >= 0.2 (DPAC saw companion light) must not be excluded (false exclusion rate reported).
Output: results/<pop>_triple.csv (wd: wd_triple.csv). Usage: python src/wd_triple.py [wd|giants|massive]
"""
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from progress import Progress
from tap import RESULTS, query, save_csv
from triple_test import ebv, r_pred


def main(pop="wd"):
    n = pd.read_csv(RESULTS / f"phase_{pop}_null.csv", dtype={"source_id": "int64"})
    w = pd.read_csv(RESULTS / f"phase_{pop}.csv", dtype={"source_id": "int64"})
    t = n[n.survives.astype(bool)][["source_id"]].merge(w, on="source_id")
    ids = t.source_id.tolist()
    extra = pd.concat([query("SELECT source_id, ra, dec, parallax_error FROM gaiadr4.gaia_source WHERE source_id IN ("
                             + ",".join(map(str, ids[i:i + 1999])) + ")", name=f"trip_{pop}_{i}_{len(ids)}")
                       for i in range(0, len(ids), 1999)])
    t = t.merge(extra, on="source_id", how="left")
    if "semi_major_axis_error" not in t:
        a = pd.read_parquet(RESULTS.parent / "data" / "dr4_nss_astro.parquet", columns=["source_id", "semi_major_axis_error"])
        t = t.merge(a.drop_duplicates("source_id"), on="source_id", how="left")
    evolved = not pop.startswith("wd")  # wd, wdfdr (#64g BH-FDR extras): main-sequence hosts, twin test only
    if evolved:
        t = t[t.M2_dark >= 1.3 * t.m1_used].copy()
    p = Progress(len(t), "E(B-V) lookups")

    def eb(r):
        p.tick()
        return ebv(r.ra, r.dec)

    with ThreadPoolExecutor(6) as ex:
        t["ebv"] = list(ex.map(eb, t.itertuples()))
    print(f"{len(t)} stars; E(B-V) missing for {int(t.ebv.isna().sum())} (marked ERROR)", flush=True)
    out = []
    for r in t.itertuples():
        if r.ebv is None or pd.isna(r.ebv):
            out.append(("ERROR", "ERROR"))
            continue
        mg0 = r.abs_g - 2.6 * r.ebv
        alpha = r.semi_major_axis - 2 * r.semi_major_axis_error
        v = []
        for twin in (False, True):
            Rp, _, _ = r_pred(alpha, r.parallax, r.period, r.m1_used, mg0, twin)
            v.append(("TWIN" if twin else "SINGLE") + ("_EXCLUDED" if np.isnan(Rp) else "_ALLOWED"))
        out.append(tuple(v))
    t["single"], t["twin"] = zip(*out) if out else ([], [])
    name = "wd_triple.csv" if pop == "wd" else f"{pop}_triple.csv"
    save_csv(t[["source_id", "ebv", "single", "twin", "M2_dark", "m1_used", "fluxratio", "abs_g"]], RESULTS / name)
    print(pd.crosstab(t.single, t.twin).to_string())
    if evolved:
        c = t[t.fluxratio >= 0.2]
        fx = (c.single.eq("SINGLE_EXCLUDED") & c.twin.eq("TWIN_EXCLUDED")).mean() if len(c) else float("nan")
        print(f"CONTROL (DPAC flux ratio >= 0.2, n={len(c)}): excluded fraction {fx:.2f} (should be ~0)")
        both = t[t.single.eq("SINGLE_EXCLUDED") & t.twin.eq("TWIN_EXCLUDED") & (t.fluxratio.fillna(0) < 0.2)]
        print(f"candidates (both excluded, DPAC flux ratio < 0.2): {len(both)}; M2 {both.M2_dark.describe().round(2).to_dict()}")
    print("DONE")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "wd")
