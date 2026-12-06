"""#44c design data: shape statistics of the cached RV-anomaly rows split at G_RVS = 12, where Lobel+2026
(arXiv 2612.02866 §2.4.1) report template-mismatch artefacts and spurious robust-amplitude shoulders
(+-200-300 km/s) for fainter stars. Distributions only; no star is inspected."""
import glob
import sys
sys.path.insert(0, "src")
import pandas as pd
from tap import CACHE

a = pd.concat([pd.read_parquet(f) for f in glob.glob(str(CACHE / "rv44_hpx2_*.parquet"))], ignore_index=True)
a["ratio"] = a.rv_amp / a.rv_sd
a["bright"] = a.grvs <= 12
cols = ["rv_amp", "rv_sd", "ratio", "rv_skewness", "rv_abbe", "rv_err", "n_rv"]
for b, g in a.groupby("bright"):
    print(f"\nG_RVS {'<= 12' if b else '12-13'}: {len(g)} rows")
    print(g[cols].describe(percentiles=[.05, .5, .95]).round(2).to_string())
    print(f"  |skew| > 3: {(g.rv_skewness.abs() > 3).mean():.3f}; amp in 150-350: {g.rv_amp.between(150, 350).mean():.3f}")
print("\nrows by G_RVS bin:")
print(pd.cut(a.grvs, [0, 10, 11, 11.5, 12, 12.5, 13]).value_counts().sort_index().to_string())
print("median rv_amp by G_RVS bin:")
print(a.groupby(pd.cut(a.grvs, [0, 10, 11, 11.5, 12, 12.5, 13]), observed=True).rv_amp.median().round(0).to_string())
print("DONE")
