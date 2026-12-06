"""Post-hoc diagnostic: real-data recall of the frozen v5 rule on the V1 alert dimmers (no tuning)."""
import hashlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
from validate_alerts import wilson

d = pd.read_csv("results/validation_v1.csv", dtype={"source_id": "int64"})
base = d[["in_vari_summary", "n_g>=40", "ruwe", "ipd_mp<=5", "G<19.5", "extgal", "scan_angle_ok"]].all(axis=1)
v5 = (d.g_range > 0.45) & (d.g_skew > 1.2) & (d.g_abbe < 0.65)
v3 = d.passes
test = d.Name.map(lambda n: int(hashlib.md5(n.encode()).hexdigest(), 16) % 2 == 1)
for lab, m in (("all", np.ones(len(d), bool)), ("test half", test), ("dev half", ~test)):
    for name, sig in (("v3", v3), ("v5", base & v5)):
        k, n = int((sig & m).sum()), int(m.sum())
        lo, hi = wilson(k, n)
        print(f"{lab:9s} {name}: {k}/{n} = {k/n:.2f} (95% CI {lo:.2f}-{hi:.2f})")
print("base cuts pass:", int(base.sum()), "of", len(d))
miss = d[base & ~v5]
print("v5 misses among base-pass, by reason:")
print("  skew<=1.2:", int((miss.g_skew <= 1.2).sum()), " abbe>=0.65:", int((miss.g_abbe >= 0.65).sum()),
      " range<=0.45:", int((miss.g_range <= 0.45).sum()))
print(miss[["Name", "Comment", "best_class", "g_range", "g_skew", "g_abbe"]].to_string(max_colwidth=60))
print("DONE")
