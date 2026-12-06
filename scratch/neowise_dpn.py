"""Gaia19dpn: NEOWISE single exposures around the 2019 event, with quality columns, and the
visit-median scatter of the 24 non-event visits (how unusual is visit 978?)."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
from tap import query
from wise import IRSA

sid, ra, dec = 6099341507268272384, 216.992252, -44.891537
q = (f"SELECT mjd, ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro, qual_frame, cc_flags, moon_masked, "
     f"w1rchi2, nb FROM neowiser_p1bs_psd "
     f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {3/3600})) = 1")
d = query(q, name=f"neowise_flags_{sid}", service=IRSA, retries=2, timeout=400)
print("columns returned:", list(d.columns), "rows", len(d))
if "mjd" not in d:
    sys.exit("no rows/columns: query failed")
d["sep"] = np.hypot((d.ra - ra) * np.cos(np.radians(dec)), d.dec - dec) * 3600
d = d.sort_values("mjd")
d["yr"] = 1858.87 + d.mjd / 365.25
d["visit"] = (d.mjd // 60).astype(int)
pd.set_option("display.width", 220)
print("rows", len(d))
ev = d[(d.yr > 2018.9) & (d.yr < 2020.2)]
print(ev[["yr", "w1mpro", "w1sigmpro", "w2mpro", "w2sigmpro", "qual_frame", "cc_flags", "moon_masked", "w1rchi2", "nb", "sep"]].round(3).to_string(index=False))
good = d[(d.qual_frame > 0) & d.w1mpro.notna() & (d.cc_flags.astype(str).str[:2] == "00")]
v = good.groupby("visit").agg(yr=("yr", "median"), n=("mjd", "size"), w1=("w1mpro", "median"), w2=("w2mpro", "median"),
                              w1e=("w1sigmpro", "median"))
base = v[(v.yr < 2018.9) | (v.yr > 2020.2)]
for b in ("w1", "w2"):
    med, sd = base[b].median(), 1.4826 * (base[b] - base[b].median()).abs().median()
    print(f"{b}: non-event visit median {med:.3f}, robust sd {sd:.3f}, max |dev| {np.abs(base[b] - med).max():.3f} over {len(base)} visits")
    for r in v[(v.yr > 2018.9) & (v.yr < 2020.2)].itertuples():
        x = getattr(r, b)
        print(f"   visit {r.Index} yr {r.yr:.3f} n={r.n}: {x:.3f}  dev {x - med:+.3f} = {(x - med) / sd:+.1f} robust sd")
print("DONE")
