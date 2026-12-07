"""Root cause of slow vari_* queries on ARI: is there a source_id index? Time a query over a tiny source_id
range (1e9 ids, ~a few sources) on tables that were fast (all_source_rvs) and slow (vari_classifier_result,
vari_summary). An indexed table answers in seconds; a full scan takes minutes regardless of the range."""
import sys
import time
sys.path.insert(0, "src")
from tap import _post_sync

ARI = "https://gaia.ari.uni-heidelberg.de/tap"
lo = 4373465352415301632 - 10**9
hi = 4373465352415301632 + 10**9
for t in ("gaiadr4.all_source_rvs", "gaiadr4.vari_summary", "gaiadr4.vari_classifier_result"):
    t0 = time.time()
    try:
        r = _post_sync(ARI, f"SELECT COUNT(*) AS n FROM {t} WHERE source_id BETWEEN {lo} AND {hi}", 600)
        print(f"{t}: {time.time() - t0:.1f}s -> {r.strip().splitlines()[-1]}", flush=True)
    except Exception as e:
        print(f"{t}: FAILED after {time.time() - t0:.0f}s {str(e)[:80]}", flush=True)
print("DONE")
