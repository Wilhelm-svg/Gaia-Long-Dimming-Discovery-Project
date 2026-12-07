"""#57 sensitivity (post hoc, not pre-registered): repeat the twin/single triple test with the photocentre orbit
size alpha/parallax lowered by 2 sigma (sigma from semi_major_axis_error and parallax_error), as #54c did for
the masses. A triple excluded only at the nominal alpha is reported as marginal."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
from triple_test import r_pred  # noqa: E402

d = pd.read_csv("results/triple_test.csv", dtype={"source_id": "int64"})
d = d[d.R_obs.notna()].copy()
s = np.hypot(d.semi_major_axis_error / d.semi_major_axis, d.parallax_error / d.parallax)
d["alpha_low"] = d.semi_major_axis * (1 - 2 * s)
for name, twin in [("single", False), ("twin", True)]:
    out = []
    for r in d.itertuples():
        Rp, Mc, beta = r_pred(r.alpha_low, r.parallax, r.period, r.m1_used, r.MG0, twin)
        v = "EXCLUDED_ASTROMETRY" if np.isnan(Rp) else ("EXCLUDED_RV" if r.R_obs + 2 * r.sR < Rp else "ALLOWED")
        out.append((Rp, v))
    d[f"R_{name}_2s"], d[f"v_{name}_2s"] = zip(*out)
c = d[d.set == "candidate"]
pd.set_option("display.width", 250)
print(c[["source_id", "period", "abs_g", "MG0", "R_obs", "sR", "v_twin", "R_twin_2s", "v_twin_2s", "v_single_2s"]]
      .round(3).to_string(index=False))
print(pd.crosstab(c.v_twin, c.v_twin_2s).to_string())
d.to_csv("results/triple_test_robust.csv", index=False)
print("DONE")
