"""#44 verification route check: epoch RVs of Gaia BH1 and BH2 from the bulk CDN (RvsEpochParametersSingle).
Pass if the number of transits and the peak-to-peak amplitude of non-outlier transits reproduce the
all_source_rvs summary (rv_nb_stat_transits_robust, rv_amplitude_robust) within 1 transit / 2 km/s."""
import sys
sys.path.insert(0, "src")
import pandas as pd
import gaia_bulk
from tap import CACHE

OUT = CACHE.parent / "rv_epoch"
ctl = pd.read_parquet(CACHE / "rv44_controls_all.parquet")
got = gaia_bulk.fetch(ctl.source_id.tolist(), outdir=OUT, product="rv_single")
for sid, d in got.items():
    print(f"\n{sid}: {len(d)} rows; columns: {list(d.columns)}")
    print(d.head(3).T.to_string())
    s = ctl[ctl.source_id == sid].iloc[0]
    flag = [c for c in d.columns if "outlier" in c.lower()]
    vcol = next(c for c in ("radial_velocity", "rv", "transit_rv") if c in d.columns) if any(
        c in d.columns for c in ("radial_velocity", "rv", "transit_rv")) else None
    print(f"  outlier columns: {flag}; rv column: {vcol}")
    if vcol:
        v = d[vcol].dropna()
        print(f"  all: n {len(v)}, amp {v.max() - v.min():.1f}")
        for f in flag:
            good = d[(d[f].astype(str).str.lower().isin(["false", "0", "f"])) & d[vcol].notna()][vcol]
            print(f"  without {f}: n {len(good)}, amp {good.max() - good.min():.1f}")
    print(f"  summary: n_robust {s.n_rv}, amp_robust {s.rv_amp:.1f}")
print("DONE")
