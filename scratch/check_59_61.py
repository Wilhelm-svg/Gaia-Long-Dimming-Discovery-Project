"""Post-hoc checks. #59: restrict to informative cases (chance agreement < 50%). #61: correlation at the exact
J2017.5 epoch (JD 2457936.875 = 2739.375 d after J2010.0) instead of the scanned value."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
sys.path.insert(0, "scratch")

d = pd.read_csv("results/desi_orbit_check.csv")
s = d[d.verdict.isin(["CONSISTENT", "INCONSISTENT"]) & ~d.candidate]
inf = s[s.chance < 0.5]
print(f"#59 scored {len(s)}; informative (chance < 50%): {len(inf)}, CONSISTENT {int(inf.consistent.sum())}")
print(inf[["source_id", "grvs", "period", "K", "res", "tol", "chance", "verdict"]].round(2).to_string(index=False))
print(f"#59 median K of scored binaries: {s.K.median():.1f} km/s; median tolerance {s.tol.median():.1f}")

import astro_phase_diag as a  # noqa: E402  (re-runs the fits; prints its own scan)

r = a.corr(2739.375)
x = a.x.assign(r_j2017_5=r)
print(f"#61 at J2017.5: |r| > 0.9 for {(np.abs(r) > 0.9).sum()}/{len(r)}; r > 0.9: {(r > 0.9).sum()}, r < -0.9: {(r < -0.9).sum()}")
print(x.groupby("set").r_j2017_5.apply(lambda v: f"{(v.abs() > 0.9).sum()}/{len(v)}").to_string())
print(x[x.r_j2017_5.abs() <= 0.9][["source_id", "set", "P", "e", "r_j2017_5"]].round(3).to_string(index=False))
print(x[x.set == "candidate"][["source_id", "P", "e", "r_j2017_5"]].round(3).to_string(index=False))
x.to_csv("results/astro_phase.csv", index=False)
print("DONE")
