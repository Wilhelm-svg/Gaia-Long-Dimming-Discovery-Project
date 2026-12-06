"""Probe: is Gaia DataLink serving DR4 epoch photometry? Uses the three best alert leads."""
import sys
import time

sys.path.insert(0, "src")
import lightcurves

IDS = [5959498364248569088, 6129723521808742656, 4268452092069152000]  # Gaia17akq, Gaia19apf, Gaia19dss
t0 = time.time()
try:
    got = lightcurves.fetch(IDS, chunk=3)
    for sid, df in got.items():
        print(sid, len(df), "rows; columns:", list(df.columns)[:14])
    print(f"OK {len(got)}/{len(IDS)} in {time.time() - t0:.0f}s")
except Exception as e:
    print(f"FAIL after {time.time() - t0:.0f}s: {str(e)[:300]}")
print("DONE")
