"""Post-hoc diagnostics for track D (do NOT change pre-registered verdicts):
 a) emission vs absorption tail counts at several thresholds and RP cuts -> empirical FDR = n_abs/n_em
 b) D1 confound check: AUC within RP-matched bins (flaring stars are brighter?)
"""
import sys; sys.path.insert(0, "src")
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from ucd_halpha import robust_sd
ep = pd.read_parquet("data/ucd_halpha_fixed.parquet").rename(columns={"ew_espucd_halpha": "ew", "ew_espucd_halpha_uncertainty": "unc"})
ep = ep[ep.ew.notna() & (ep.unc > 0) & (ep.flags_espucd <= 3)].copy()
ep = ep[ep.groupby("source_id").ew.transform("size") >= 8]
ep["med"] = ep.groupby("source_id").ew.transform("median")
ep["z"] = (ep.ew - ep.med) / np.sqrt(ep.unc ** 2 + 0.68 ** 2)
src = pd.read_parquet("data/cache/ucd_src.parquet")
ep = ep.merge(src[["source_id", "phot_rp_mean_mag", "parallax"]], on="source_id")
print("a) tail counts: emission (z<=-t) vs absorption (z>=t); FDR estimate = abs/em")
for rpcut in (99, 15.5, 15.0):
    e = ep[ep.phot_rp_mean_mag < rpcut]
    for t in (5, 7, 10, 15):
        em, ab = int((e.z <= -t).sum()), int((e.z >= t).sum())
        print(f"  RP<{rpcut:<5} t={t:<3} n_epochs={len(e):6d} em={em:4d} abs={ab:4d} FDR~{ab / max(em, 1):.2f}")
s = pd.read_parquet("results/ucd_source_stats.parquet")
print("\nb) D1 within RP bins (flaring n, AUC):")
s["rpb"] = pd.cut(s.rp, [0, 14, 15, 16, 25])
for b, g in s.groupby("rpb", observed=True):
    if g.flaring.sum() >= 3 and (~g.flaring).sum() > 10:
        print(f"  {b}: n_flaring={int(g.flaring.sum())} n={len(g)} AUC={roc_auc_score(g.flaring, g.f_em + 1e-6 * -g.zmin):.3f}")
print("  RP of flaring median", s[s.flaring].rp.median(), "vs others", s[~s.flaring].rp.median())
# source-level: number of sources with >=2 emission epochs vs >=2 absorption epochs (persistent / repeat events)
for k in (2, 3):
    print(f"sources with >= {k} emission excursions: {(s.n_em >= k).sum()}; with >= {k} absorption: {(s.n_abs >= k).sum()}")
print("DONE")
