"""#57 validation diagnostic (post hoc). The pre-registered validation compared R_obs with the *smallest* R over
all companion masses that fit alpha. For a luminous binary alpha has two solutions: a faint low-mass companion
(R ~ 1) and the real, brighter one (R > 1), so the smallest-R rule tests the wrong branch. Here R is predicted
(a) at the root nearest DPAC's own m2 (NssMasses) and (b) from DPAC's m1, m2 and flux ratio directly:
beta = fr / (1 + fr), f = m2 / (m1 + m2), R = f / |f - beta|. Both are independent of the RVs."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
from triple_test import mg_ms  # noqa: E402

d = pd.read_csv("results/triple_test.csv", dtype={"source_id": "int64"})
m = pd.read_parquet("data/dr4_nss_masses.parquet")
b = d[(d.set == "baseline") & d.R_obs.notna()].merge(m, on="source_id", how="left")


def roots(alpha, plx, P_d, M1, MG0):
    Mc = np.geomspace(0.08, 4.0, 4000)
    beta = 10 ** (-0.4 * (mg_ms(Mc) - MG0))
    f = Mc / (M1 + Mc)
    g = plx * ((M1 + Mc) * (P_d / 365.25) ** 2) ** (1 / 3) * np.abs(f - beta) - alpha
    i = np.where((beta[:-1] < 1) & (np.sign(g[:-1]) != np.sign(g[1:])))[0]
    return Mc[i], f[i] / np.abs(f[i] - beta[i])


out = []
for r in b.itertuples():
    mc, R = roots(r.semi_major_axis, r.parallax, r.period, r.m1_used, r.MG0)
    k = int(np.argmin(np.abs(mc - r.m2))) if len(mc) and pd.notna(r.m2) else None
    fr = r.fluxratio
    f = r.m2 / (r.m1 + r.m2) if pd.notna(r.m2) else np.nan
    Rd = f / abs(f - fr / (1 + fr)) if pd.notna(fr) and pd.notna(f) else np.nan
    out.append({"source_id": r.source_id, "m1": r.m1, "m2": r.m2, "fluxratio": fr, "method": r.combination_method,
                "n_roots": len(mc), "Mc_near": mc[k] if k is not None else np.nan, "R_near": R[k] if k is not None else np.nan,
                "R_dpac": Rd, "R_obs": r.R_obs, "sR": r.sR})
v = pd.DataFrame(out)
for col in ["R_near", "R_dpac"]:
    x = v[v[col].notna()]
    ratio = x.R_obs / x[col]
    within = (np.abs(x.R_obs - x[col]) < 2 * x.sR).mean()
    print(f"{col}: n={len(x)}, median R_obs/R_pred {ratio.median():.2f}, within 2 sigma {within:.0%}, "
          f"Spearman {x.R_obs.corr(x[col], method='spearman'):.2f}")
print(f"R_obs >= 1.3 in {(v.R_obs >= 1.3).mean():.0%} of the luminous binaries")
pd.set_option("display.width", 250)
print(v.round(3).to_string(index=False))
v.to_csv("results/triple_test_validation.csv", index=False)
print("DONE")
