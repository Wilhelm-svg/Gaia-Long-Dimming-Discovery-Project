"""Time each GAVO query of rv_external for one star (HD 1590, a known SB1), to find the slow one."""
import sys
import time
sys.path.insert(0, "src")
from rv_external import QUERIES, tap

ra, dec = 5.0119, -1.8786  # approximate; replaced below from the candidates file
import pandas as pd
c = pd.read_csv("results/rv_candidates_checked.csv")
r = c[c.source_id == 4974177860894303744].iloc[0]
for name, q in QUERIES.items():
    t0 = time.time()
    try:
        d = tap(q.format(ra=r.ra, dec=r.dec, r=3 / 3600))
        print(f"{name}: {len(d)} rows in {time.time() - t0:.1f}s", flush=True)
        if len(d):
            print(d.head(5).to_string(index=False), flush=True)
    except Exception as e:
        print(f"{name}: ERROR after {time.time() - t0:.1f}s {e}", flush=True)
print("DONE")
