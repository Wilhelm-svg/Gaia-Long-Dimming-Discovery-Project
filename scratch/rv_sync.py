"""#44f physics check of the 12 new SB1 candidates: a short-period binary (P < ~10 d) around a dwarf is
tidally synchronised, so v sin i ~ 2 pi R sin i / P. Compare with the measured DR4 vbroad (which also holds
macroturbulence, so it is an upper bound on v sin i). Implied sin i = vbroad / v_eq; if sin i << 1 the
companion mass rises as M2_min / sin i, or the Lomb-Scargle period is an alias. R from a main-sequence
mass-radius relation (R ~ M^0.8) with M from M_G (rv_rank.m1_from_mg)."""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from rv_rank import m1_from_mg, m2_min

c = pd.read_csv("results/rv_candidates_checked.csv", dtype={"source_id": "int64"})
t = pd.read_csv("results/rv_top_robust.csv", dtype={"source_id": "int64"})[["source_id", "vbroad", "rv_amp", "rv_sd"]]
c = c[(c.status == "BINARITY_UNKNOWN") & ~c.dr3_nss].merge(t, on="source_id", how="left", suffixes=("", "_t"))
c["m1"] = m1_from_mg(c.abs_g)
c["r1"] = c.m1 ** 0.8
c["v_eq"] = 2 * np.pi * c.r1 * 696000 / (c.period_d * 86400)
vb = c.vbroad_t if "vbroad_t" in c else c.vbroad
c["sini_max"] = (vb / c.v_eq).clip(upper=1)
c["m2_min"] = m2_min(c.K, c.period_d, c.m1)
c["m2_if_sync"] = m2_min(c.K / c.sini_max, c.period_d, c.m1)
pd.set_option("display.width", 220)
print(c[["source_id", "simbad_id", "gmag", "abs_g", "m1", "period_d", "K", "m2_min", "v_eq", "vbroad" if "vbroad" in c else "vbroad_t",
         "sini_max", "m2_if_sync", "n_epochs"]].round(3).sort_values("period_d").to_string(index=False))
c.to_csv("results/rv_sync.csv", index=False)
print("DONE")
