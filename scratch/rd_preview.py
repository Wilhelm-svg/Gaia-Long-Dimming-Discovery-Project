"""Preview: triage of the red-dwarf DR4 G light curves already fetched (data/lc_g), same rules as rd_census."""
import glob
import os
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from alert_census import event_features, triage

hits = pd.read_csv("results/rd_dimmers.csv", dtype={"source_id": "int64"}).set_index("source_id")
rows = []
for p in glob.glob("data/lc_g/*.parquet"):
    sid = int(os.path.basename(p).split(".")[0])
    f = event_features(pd.read_parquet(p), np.random.default_rng(0))
    f["triage"] = triage(f) if f["n_g"] >= 10 else "NO_LC"
    rows.append({"source_id": sid, **f})
d = pd.DataFrame(rows).join(hits[["gmag", "bp_rp", "abs_g", "b", "best_class", "g_range"]], on="source_id")
print(len(d), "fetched")
print(d.triage.value_counts().to_string())
k = d[d.triage.isin(["SINGLE_EVENT", "LONG_STATE", "REPEATER"]) & (d.depth >= 0.8) & (d.asym_m > 0.25)]
print("dipping events depth >= 0.8:", len(k))
print(k.sort_values("depth", ascending=False)[["source_id", "triage", "depth", "faint_span_d", "n_episodes", "gmag",
                                                "bp_rp", "abs_g", "b", "best_class"]].round(2).to_string(index=False))
print("DONE")
