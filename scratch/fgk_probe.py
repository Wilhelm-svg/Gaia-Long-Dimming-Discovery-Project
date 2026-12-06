"""Why does one FGK v5 chunk take ~600 s on ARI? Time query variants on one level-2 chunk (no caching)."""
import sys
import time
sys.path.insert(0, "src")
from tap import _post_sync
from dimming import ADQL
from rd_dimmers import POPS

ARI = "https://gaia.ari.uni-heidelberg.de/tap"
cfg = POPS["fgk"]
p = 40
lo, hi = p * cfg["span"], (p + 1) * cfg["span"] - 1
full = ADQL.format(lo=lo, hi=hi, skew=1.2, abbe=0.65, rng=0.45) + cfg["pop"]
vs_only = f"""SELECT COUNT(*) AS n FROM gaiadr4.vari_summary AS v WHERE v.source_id BETWEEN {lo} AND {hi}
  AND v.num_selected_g_fov >= 40 AND v.range_mag_g_fov > 0.45 AND v.skewness_mag_g_fov > 1.2 AND v.abbe_mag_g_fov < 0.65"""
no_spur = full.replace("LEFT OUTER JOIN gaiadr4.spurious_signal AS s ON s.source_id = v.source_id", "") \
    .replace(",\n       s.phot_g_scanangle_sig24 AS sig24, s.astro_scanangle_sig35 AS sig35", "")
for name, q in [("vari_summary only (count)", vs_only), ("no spurious join", no_spur), ("full", full)]:
    t0 = time.time()
    try:
        txt = _post_sync(ARI, q, 900)
        print(f"{name}: {len(txt.splitlines()) - 1} rows in {time.time() - t0:.0f}s", flush=True)
    except Exception as e:
        print(f"{name}: FAILED after {time.time() - t0:.0f}s: {str(e)[:150]}", flush=True)
print("DONE")
