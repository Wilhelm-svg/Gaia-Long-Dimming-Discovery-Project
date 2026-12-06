"""Offline preview of trial #44b on the RV chunks cached so far (data/cache/rv44_hpx2_*.parquet):
same cuts and score as src/rv_rank.py, no network. Shows what kind of objects dominate the top."""
import glob
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from rv_rank import m1_from_mg, m2_min

fs = sorted(glob.glob("data/cache/rv44_hpx2_*.parquet"))
d = pd.concat([pd.read_parquet(f) for f in fs], ignore_index=True)
d = d[~d.sb2.astype(str).str.lower().isin(["true", "1", "t"])]
d["abs_g"] = d.gmag + 5 * np.log10(d.parallax.clip(lower=0.01) / 100)
print(f"{len(fs)} chunks cached, {len(d)} rows")
print("pvar:", d.pvar.fillna("NULL").value_counts().to_dict())
print("abs_g quantiles:", d.abs_g.quantile([.1, .5, .9]).round(2).to_dict(), "| bp_rp:", d.bp_rp.quantile([.1, .5, .9]).round(2).to_dict())
k = d[(d.abs_g > 3.5) & d.bp_rp.between(0.5, 1.6) & (d.vbroad.isna() | (d.vbroad < 30)) & d.t_teff.between(4000, 7000)].copy()
k["score"] = k.rv_amp / k.rv_err.clip(lower=1)
k["m2_min_1d"] = m2_min(k.rv_amp / 2, 1.0, m1_from_mg(k.abs_g))
k["m2_min_10d"] = m2_min(k.rv_amp / 2, 10.0, m1_from_mg(k.abs_g))
print(f"FGK dwarfs after cuts: {len(k)} ({len(k) / len(d):.3f}); rv_amp quantiles {k.rv_amp.quantile([.5, .9, .99]).round(0).to_dict()}")
print("sa_sig (scan-angle RV signal) quantiles:", k.sa_sig.quantile([.5, .9, .99]).round(1).to_dict())
cols = ["source_id", "gmag", "abs_g", "bp_rp", "parallax", "rv_amp", "rv_err", "n_rv", "rv_abbe", "rv_skewness", "vbroad",
        "sa_sig", "score", "m2_min_1d", "m2_min_10d", "b"]
print(k.sort_values("score", ascending=False)[cols].head(30).round(2).to_string(index=False))
print("DONE")
