"""Trial #64c: can an inner twin main-sequence pair (a hierarchical triple) mimic the #64 WD-mass dark companions?
Same astrometric argument as #57 (Shahaf+2019/2023; triple_test.r_pred), the part of #57 that passed its
baseline (0 false exclusions on 38 luminous binaries). No RVs used. Extinction: full S&F dust column (largest
extinction = brightest primary = hardest to exclude), as #57. Robust: alpha lowered by 2 sigma.
Pre-registered (trial_log #64c): TWIN_EXCLUDED if no twin-pair mass reproduces alpha - 2 sigma_alpha with beta < 1.
Output: results/wd_triple.csv. Usage: python src/wd_triple.py
"""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from tap import RESULTS, save_csv
from triple_test import ebv, r_pred


def main():
    n = pd.read_csv(RESULTS / "phase_wd_null.csv", dtype={"source_id": "int64"})
    a = pd.read_csv(RESULTS / "astro_triage.csv", dtype={"source_id": "int64"}, low_memory=False).drop_duplicates("source_id")
    t = n[n.survives.astype(bool)][["source_id"]].merge(a, on="source_id")
    with ThreadPoolExecutor(4) as ex:
        t["ebv"] = list(ex.map(lambda r: ebv(r.ra, r.dec), t.itertuples()))
    print(f"{len(t)} stars; E(B-V) missing for {int(t.ebv.isna().sum())} (marked ERROR)", flush=True)
    out = []
    for r in t.itertuples():
        if r.ebv is None or pd.isna(r.ebv):
            out.append("ERROR")
            continue
        mg0 = r.abs_g - 2.6 * r.ebv
        alpha = r.semi_major_axis - 2 * r.semi_major_axis_error
        Rp, _, _ = r_pred(alpha, r.parallax, r.period, r.m1_used, mg0, True)
        out.append("TWIN_EXCLUDED" if np.isnan(Rp) else "TWIN_ALLOWED")
    t["twin"] = out
    save_csv(t[["source_id", "ebv", "twin"]], RESULTS / "wd_triple.csv")
    print(t.twin.value_counts().to_string())
    print("DONE")


if __name__ == "__main__":
    main()
