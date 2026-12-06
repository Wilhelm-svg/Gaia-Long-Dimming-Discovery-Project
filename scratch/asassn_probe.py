"""Probe ASAS-SN Sky Patrol v2 (pyasassn/skypatrol client) on Gaia20dhm and Gaia19dpn (control, a known
1.8-mag 2019 event at G 17.6, near ASAS-SN's limit). Prints the API we get back, then yearly medians."""
import sys
import time
import pandas as pd

from pyasassn.client import SkyPatrolClient

targets = {"Gaia20dhm": (256.204945, -53.388524), "Gaia19dpn": (216.992252, -44.891537)}
t0 = time.time()
c = SkyPatrolClient()
print("client ok", round(time.time() - t0, 1), "s", flush=True)
for name, (ra, dec) in targets.items():
    lcs = c.cone_search(ra_deg=ra, dec_deg=dec, radius=5 / 3600, catalog="master_list", download=True, threads=1)
    print(name, type(lcs), flush=True)
    d = lcs.data if hasattr(lcs, "data") else pd.DataFrame()
    print(d.columns.tolist() if len(d) else "no data", len(d), flush=True)
    if len(d):
        d.to_csv(f"data/cache/asassn_{name}.csv", index=False)
        d = d[(d.mag_err < 0.2) & (d.limit > d.mag)] if "limit" in d else d
        d["yr"] = 1858.87 + (d.jd - 2400000.5) / 365.25
        d["b"] = (d.yr * 2).round() / 2
        print(d.groupby(["phot_filter", "b"]).mag.agg(["size", "median"]).round(2).to_string(), flush=True)
print("DONE")
