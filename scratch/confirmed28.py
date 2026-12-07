"""Assemble the 28 phase-locked confirmed dark companions (#62/#63): masses (#54c), photometry, DPAC flux
ratio, and an ADS full-text check for the 14 not checked in #56 (control Gaia BH2 first).
Output: results/dark28.csv."""
import sys
import time

import pandas as pd

sys.path.insert(0, "src")
from ads_check import search, token  # noqa: E402

p = pd.read_csv("results/phase_null.csv", dtype={"source_id": "int64"})
p = p[(p.set == "candidate") & p.survives]
r = pd.read_csv("results/phase_rvtest.csv", dtype={"source_id": "int64"})[["source_id", "period", "eccentricity", "K", "K_pred", "chi2_red"]]
n = pd.read_csv("results/ns_candidates_new.csv", dtype={"source_id": "int64"})
keep = [c for c in ["source_id", "M2_dark", "m1_used", "robust2s", "gmag", "abs_g", "bp_rp"] if c in n.columns]
m = pd.read_parquet("data/dr4_nss_masses.parquet", columns=["source_id", "m1", "m2", "m2_lower", "fluxratio"])
pos = pd.read_parquet("data/dr4_nss_astro.parquet", columns=["source_id", "ra", "dec"]).drop_duplicates("source_id")
d = p.merge(r, on="source_id").merge(n[keep], on="source_id", how="left").merge(m, on="source_id", how="left").merge(pos, on="source_id", how="left")
old = set(pd.read_csv("results/cc_dark_confirmed.csv", dtype={"source_id": "int64"}).source_id)
d["in_55"] = d.source_id.isin(old)
tok = token()
nb, _ = search('full:"5870569352746779008"', tok)
print(f"ADS control Gaia BH2: {nb} papers")
ads = []
for s in d.source_id:
    if s in old:
        ads.append(0)  # #56: 0 papers for all 17
        continue
    try:
        k, top = search(f'full:"{s}"', tok)
    except RuntimeError as e:
        k, top = -1, str(e)
    ads.append(k)
    print(s, k, top[:120], flush=True)
    time.sleep(1)
d["ads_n"] = ads
d = d.sort_values("snr", ascending=False)
d.to_csv("results/dark28.csv", index=False)
pd.set_option("display.width", 260)
print(d[["source_id", "in_55", "grvs", "period", "eccentricity", "snr", "ratio", "M2_dark", "m1_used", "m2_lower", "fluxratio",
         "gmag", "abs_g", "bp_rp", "ads_n"]].round(2).to_string(index=False))
print("DONE")
