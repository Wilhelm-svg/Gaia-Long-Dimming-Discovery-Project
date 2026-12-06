"""Is ESA DataLink back? One known source (Gaia19dpn), 60 s timeout."""
import sys
import time
sys.path.insert(0, "src")
import lightcurves

t0 = time.time()
try:
    parts = lightcurves._download([6099341507268272384], retries=1, timeout=60)
    print("DataLink OK", [len(p) for p in parts], f"{time.time() - t0:.0f}s")
except Exception as e:
    print("DataLink FAIL", str(e)[:150], f"{time.time() - t0:.0f}s")
print("DONE")
