"""First look at the red-dwarf channel's tier A/B/C rows: Gaia DR4 G light curve by half-year, DR4 colour
slope where full columns exist, and the evidence row."""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from alert_census import event_features
from rd_census import gaia_lc

c = pd.read_csv("results/candidates.csv", dtype={"source_id": "int64"})
c = c[(c.scope == "_rd") & c.tier.isin(["A", "B", "C"])].sort_values(["tier", "depth"], ascending=[True, False])
print(len(c), "red-dwarf channel rows in tiers A/B/C")
cols = ["Name", "tier", "triage", "gmag", "abs_g", "bp_rp0", "b", "dec", "depth", "faint_span_d", "confirmed_by", "nb6_n",
        "skymapper", "neowise", "ztf", "asassn"]
print(c[[k for k in cols if k in c]].round(2).to_string(index=False))
for r in c.head(8).itertuples():
    lc = gaia_lc(r.Name, r.source_id).sort_values("g_obs_time")
    lc["bin"] = ((2010 + lc.g_obs_time / 365.25) * 2).round() / 2
    s = lc.groupby("bin").g_mag.median().round(2)
    f = event_features(lc, np.random.default_rng(0))
    print(f"\n{r.Name} tier {r.tier}: col_slope {f.get('col_slope')} +- {f.get('col_slope_err')}  "
          f"(n faint {f.get('n_col_faint')}); half-year G:", " ".join(f"{k:.1f}:{v}" for k, v in s.items()))
print("DONE")
