"""Validate the bulk route (src/gaia_bulk.py) against DataLink light curves already in data/lc:
for 3 cached sources, read them from the bulk files and compare transit_id and g_mag/bp_mag/rp_mag
exactly. Reads through gaia_bulk internals, so nothing in data/lc is overwritten."""
import glob
import os
import sys
import time
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import gaia_bulk as gb

cached = sorted(glob.glob("data/lc/*.parquet"), key=os.path.getsize)
sids = [int(os.path.basename(p).split(".")[0]) for p in cached[-3:]]  # three well-sampled light curves
regions, cache = gb.files(), gb._footers()
ok = 0
for s in sids:
    t0 = time.time()
    path, size, rgs = gb.locate(s, regions, cache)
    f = gb.HTTPRange(gb.BASE + path, size)
    d = pq.ParquetFile(f).read_row_groups(rgs, columns=gb.COLS).to_pandas()
    d = d[d.source_id == s].sort_values("transit_id").reset_index(drop=True)
    ref = pd.read_parquet(f"data/lc/{s}.parquet").sort_values("transit_id").reset_index(drop=True)
    same = len(ref) == len(d) and np.array_equal(ref.transit_id.values, d.transit_id.values) and all(
        np.allclose(ref[c].values, d[c].values, equal_nan=True) for c in ("g_mag", "bp_mag", "rp_mag", "g_obs_time"))
    ok += same
    print(s, path.split("/")[-1], "rg", rgs, "rows bulk/datalink", len(d), len(ref), "IDENTICAL" if same else "DIFFERENT",
          f"{f.fetched / 1e6:.0f} MB {time.time() - t0:.0f}s", flush=True)
print(f"VALIDATION {'PASS' if ok == len(sids) else 'FAIL'}: {ok}/{len(sids)} identical")
print("DONE")
