"""NEOWISE visit medians for Gaia20emj (event 2020.4-2022.5 in ZTF)."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
import wise

sid, ra, dec = 139780157325418240, 42.817051315627154, 33.95616688685477
print("AllWISE:", wise.allwise(sid, ra, dec))
d = wise.neowise(sid, ra, dec)
d = d[(d.qual_frame > 0) & d.w1mpro.notna()].copy()
d["yr"] = 1858.87 + d.mjd / 365.25
d["visit"] = (d.mjd // 60).astype(int)
v = d.groupby("visit").agg(yr=("yr", "median"), n=("mjd", "size"), w1=("w1mpro", "median"), w2=("w2mpro", "median"))
ev = (v.yr > 2020.4) & (v.yr < 2022.3)
b = v[~ev]
for f in ("w1", "w2"):
    med, sd = b[f].median(), 1.4826 * (b[f] - b[f].median()).abs().median()
    v[f"d{f}"] = v[f] - med
    v[f"z{f}"] = (v[f] - med) / sd
    print(f"{f}: baseline median {med:.3f} robust sd {sd:.3f} over {len(b)} visits")
v["in_event"] = ev
print(v.round(3).to_string())
print("DONE")
