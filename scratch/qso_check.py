"""Which tier A/B candidates look extragalactic? Columns available in the census + NEOWISE W1-W2."""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from tap import CACHE

c = pd.concat([pd.read_csv("results/alert_census.csv"), pd.read_csv("results/alert_census_post.csv")])
print([k for k in c.columns])
e = pd.read_csv("results/candidates.csv", dtype={"source_id": "int64"})
e = e[e.tier.isin(["A", "B"])]
cols = [k for k in ["parallax", "plx_snr", "pmra", "pmdec", "pm", "best_class", "dr4_extragal", "ruwe"] if k in c]
e = e.merge(c[["Name"] + cols], on="Name", how="left")
w12 = []
for s in e.source_id:
    f = CACHE / f"neowise_{s}.parquet"
    if f.exists():
        d = pd.read_parquet(f)
        w12.append(round(float(np.nanmedian(d.w1mpro - d.w2mpro)), 2))
    else:
        w12.append(np.nan)
e["w1w2"] = w12
print(e[["Name", "tier", "gmag", "bp_rp0", "b", "abs_g", "w1w2"] + cols].to_string())
print("DONE")
