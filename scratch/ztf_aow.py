"""ZTF light curve for census lead Gaia19aow (independent instrument; dec +13)."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
from deep_vet import ztf_lc, lc_summary
import alert_lc

c = pd.read_csv("results/alert_census.csv", dtype={"source_id": "int64"})
r = c[c.Name == "Gaia19aow"].iloc[0]
a = alert_lc.fetch("Gaia19aow")
a["mjd"] = a.g_obs_time + 2455197.5 - 2400000.5
a["yr"] = 1858.87 + a.mjd / 365.25
print("Gaia alert LC by half-year:")
print(a.groupby((a.yr * 2).astype(int) / 2).g_mag.agg(["size", "median", "max"]).round(2).to_string())
z = ztf_lc(r.source_id, r.ra, r.dec)
print("ZTF rows (catflags==0):", len(z))
if len(z):
    z["yr"] = 1858.87 + z.mjd / 365.25
    print(z.groupby(["filtercode", (z.yr * 2).astype(int) / 2]).mag.agg(["size", "median", "max"]).round(2).to_string())
    rep, p = lc_summary(z)
    print(rep)
print("DONE")
