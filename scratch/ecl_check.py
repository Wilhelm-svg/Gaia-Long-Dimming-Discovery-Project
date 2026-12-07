"""Two of the three non-DPAC BH-like orbits sit ~10 deg from the south ecliptic pole with almost the same P, a and
parallax. Gaia scans the ecliptic poles in a special pattern, so test: is the fraction of M2_dark > m1 triage rows at
high ecliptic latitude (|beta| > 60) larger than for all quality orbits? Split by period."""
import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u

def beta(d):
    return SkyCoord(d.ra.values * u.deg, d.dec.values * u.deg).barycentrictrueecliptic.lat.deg

a = pd.read_parquet("data/dr4_nss_astro.parquet")
q = a[(a.significance >= 20) & (a.parallax / a.parallax_error >= 20)].copy()
t = pd.read_csv("results/astro_triage.csv")
q["beta"] = beta(q)
t["beta"] = beta(t)
for lo, hi in [(30, 150), (150, 500), (500, 1500)]:
    fq = (q[(q.period >= lo) & (q.period < hi)].beta.abs() > 60).mean()
    tt = t[(t.period >= lo) & (t.period < hi)]
    print(f"P {lo}-{hi} d: |beta|>60 fraction all quality {fq:.3f}; triage rows {(tt.beta.abs() > 60).mean():.3f} (n={len(tt)}); "
          f"BH/NS rows {(tt[tt.cls != 'WD_LIKE'].beta.abs() > 60).mean():.3f} (n={(tt.cls != 'WD_LIKE').sum()})")
for s in [5495274698044307584, 5482419311171495808, 2293405887733040640]:
    print(s, "beta", round(float(t[t.source_id == s].beta.iloc[0]), 1))
print("DONE")
