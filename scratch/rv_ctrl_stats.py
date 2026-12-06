import sys
sys.path.insert(0, "src")
import pandas as pd
from rv_epochs import OUT, clean, stats, pair_reject, epochs
for sid in (4373465352415301632, 5870569352746779008):
    d = clean(pd.read_parquet(OUT / f"{sid}.parquet"))
    print(sid, {k: (round(float(v), 4) if not isinstance(v, str) else v) for k, v in stats(d).items()})
    t, v, e = (d[c].to_numpy(float) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
    bad = pair_reject(t, v, e)
    print("  rejected:", v[bad].round(1).tolist())
    te, ve, ee = epochs(t[~bad], v[~bad], e[~bad])
    print("  epochs:", ve.round(1).tolist())
print("DONE")
