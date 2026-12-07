"""Is ESA TAP back? Time one small DR4 query on ESA and ARI."""
import sys
import time
sys.path.insert(0, "src")
from tap import _post_sync, GAIA_MIRRORS

q = "SELECT TOP 3 source_id, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE source_id BETWEEN 4373465352415301632 AND 4373465352415401632"
for s in GAIA_MIRRORS:
    t0 = time.time()
    try:
        r = _post_sync(s, q, 120)
        print(f"{s}: OK {time.time() - t0:.1f}s, {len(r.splitlines()) - 1} rows")
    except Exception as e:
        print(f"{s}: FAIL {time.time() - t0:.1f}s {str(e)[:100]}")
print("DONE")
