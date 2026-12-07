"""Trial #49c: are the 140 new hot-subdwarf candidates reddened single sdBs or sdB + cool-star composites?

One-sided test with the full line-of-sight dust column as an upper bound on extinction: Schlafly &
Finkbeiner (2011) E(B-V) from the IRSA DUST service (SFD maps recalibrated). The candidates lie at ~3 kpc
(parallax ~0.33 mas), mostly beyond the dust layer, so the column is close to their true extinction away from
the plane and an overestimate in it. (BP-RP)_0,min = BP-RP - 1.34 E(B-V) (hot-star coefficient).
Single sdBs have (BP-RP)_0 of about -0.45 to -0.25 (Geier+2022 colour range); a cool companion makes it redder.
Pre-registered (docs/trial_log.md #49c): COMPOSITE if (BP-RP)_0,min > -0.05 (redder than any single sdB even
with the maximum extinction); CONSISTENT_SINGLE if < -0.2; otherwise UNDECIDED. Same rule on SIMBAD-known
DR4 SDB-class stars as a comparison (results/ap_check.csv role == control).
Output: results/sdb_redden.csv. Usage: python src/sdb_redden.py
"""
import re
import time

import numpy as np
import pandas as pd
import requests

from tap import CACHE, RESULTS, save_csv

DIR = CACHE / "irsa_dust"


def ebv(ra, dec):
    DIR.mkdir(parents=True, exist_ok=True)
    f = DIR / f"{ra:.4f}_{dec:+.4f}.txt"
    if f.exists():
        return float(f.read_text())
    for k in range(4):
        try:
            r = requests.get("https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust",
                             params={"locstr": f"{ra} {dec} equ j2000", "regSize": "2.0"}, timeout=120)
            m = re.search(r"<refPixelValueSandF>\s*([\d.]+)", r.text)
            if m:
                f.write_text(m.group(1))
                return float(m.group(1))
        except Exception:
            pass
        time.sleep(15 * (k + 1))  # IRSA drops TLS connections under load (2026-12-07): wait and retry
    return np.nan  # ERROR: no value, never zero extinction


def classify(c):
    return np.where(c.isna(), "ERROR", np.where(c > -0.05, "COMPOSITE", np.where(c < -0.2, "CONSISTENT_SINGLE", "UNDECIDED")))


def main():
    cand = pd.read_csv(RESULTS / "sdb_new_candidates.csv", dtype={"source_id": "int64"}).assign(set="candidate")
    a = pd.read_csv(RESULTS / "ap_check.csv", dtype={"source_id": "int64"})
    # 4,863 known SDB-class stars: a fixed random 200 is enough for a comparison (IRSA DUST takes ~10 s a call)
    ctrl = a[(a.cls == "SDB") & (a.role == "control")].sample(200, random_state=1).assign(set="control")
    t = pd.concat([cand[["source_id", "ra", "dec", "l", "b", "gmag", "bp_rp", "set"]],
                   ctrl[["source_id", "ra", "dec", "l", "b", "gmag", "bp_rp", "set"]]], ignore_index=True)
    from concurrent.futures import ThreadPoolExecutor
    print(f"{len(t)} positions ({(t.set == 'candidate').sum()} candidates)", flush=True)
    with ThreadPoolExecutor(4) as ex:  # 4 parallel calls: polite to IRSA, 4x faster
        t["ebv_sf11"] = list(ex.map(lambda r: ebv(r.ra, r.dec), t.itertuples()))
    print(f"E(B-V) for {t.ebv_sf11.notna().sum()} / {len(t)}", flush=True)
    t["bp_rp0_min"] = t.bp_rp - 1.34 * t.ebv_sf11
    t["verdict"] = classify(t.bp_rp0_min)
    save_csv(t, RESULTS / "sdb_redden.csv")
    print(pd.crosstab(t.set, t.verdict).to_string())
    for s in ["candidate", "control"]:
        x = t[t.set == s]
        print(f"{s}: n {len(x)}, median BP-RP {x.bp_rp.median():.2f}, median E(B-V) {x.ebv_sf11.median():.2f}, "
              f"median (BP-RP)0,min {x.bp_rp0_min.median():.2f}, median |b| {x.b.abs().median():.1f}")
    pd.set_option("display.width", 200)
    print(t[(t.set == "candidate") & (t.verdict == "COMPOSITE")].sort_values("bp_rp0_min", ascending=False)
          .round(2).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
