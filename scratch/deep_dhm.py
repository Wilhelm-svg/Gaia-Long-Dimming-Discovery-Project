"""First look at tier-A Gaia20dhm: Gaia alert light curve by half-year, the evidence row, and the
SkyMapper / NEOWISE data around the event (all from caches written by evidence.py)."""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
import alert_lc
from tap import CACHE

NAME = sys.argv[1] if len(sys.argv) > 1 else "Gaia20dhm"
e = pd.read_csv("results/candidates.csv", dtype={"source_id": "int64"})
r = e[e.Name == NAME].iloc[0]
print(r[[c for c in e.columns if not c.endswith("_err")]].dropna().to_string())
a = alert_lc.fetch(NAME)
a["yr"] = 2010.0 + (a.g_obs_time + 2455197.5 - 2455197.5) / 365.25  # g_obs_time is days from 2010.0
a["bin"] = (a.yr * 4).round() / 4
print(a.groupby("bin").g_mag.agg(["size", "median", "min", "max"]).round(2).to_string())
c = pd.read_csv("results/alert_census_post.csv")
c = c[c.Name == NAME]
print(c[["teff", "ruwe", "ipd_mp", "parallax", "plx_snr", "bp_rp", "ag", "best_class", "asym_m", "n_episodes"]].to_string())
sid = int(r.source_id)
f = CACHE / f"neowise_{sid}.parquet"
if f.exists():
    w = pd.read_parquet(f)
    w = w[(w.qual_frame > 0) & w.w1mpro.notna()]
    w["yr"] = 1858.87 + w.mjd / 365.25  # MJD 0 = 1858-11-17
    w["v"] = (w.yr * 2).round() / 2
    print("NEOWISE visits:")
    print(w.groupby("v")[["w1mpro", "w2mpro"]].median().round(3).to_string())
print("DONE")
