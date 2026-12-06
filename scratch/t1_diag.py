"""POST-HOC diagnostic for the T1 failure (not a new test; does not change pass/fail).
non_single_star bits (DR4 all_source_flags): bit0 astrometric, bit1 spectroscopic, bit2 eclipsing,
bit3 resolved (per DR3/DR4 docs). Hypotheses:
 H1 only spectroscopic binaries should show RV excess (astrometric/eclipsing ones often have
    long periods or small K)
 H2 conditioning on DR4 class absorbs the signal (ECL class median is already high)."""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

d = pd.read_parquet("results/mm_bright_n40_s1_mm_scored.parquet")
d = d[d["rv_resid"].notna()]
f = d["nss_flag"].fillna(0).astype(int)
for name, bit in [("astrometric", 0), ("spectroscopic", 1), ("eclipsing", 2), ("resolved", 3)]:
    y = ((f.to_numpy() >> bit) & 1).astype(int)
    print(f"{name:14s} n={int(y.sum()):6d}  AUC(rv_z)={roc_auc_score(y, d['rv_resid']):.3f}")
# H2: unconditioned score (G x colour only, ignoring class)
raw = d["l_rv"] - d.groupby(["gbin"])["l_rv"].transform("median")
y = (f > 0).astype(int)
print(f"any-binary AUC with class-conditioned z = {roc_auc_score(y, d['rv_resid']):.3f}; "
      f"with G-only baseline = {roc_auc_score(y, raw):.3f}")
print("binary fraction by class:\n", d.assign(b=y).groupby("cls")["b"].agg(["mean", "size"]).sort_values("size", ascending=False).head(8))
