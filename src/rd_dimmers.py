"""All-sky search for one-off dimming events in off-plane main-sequence red dwarfs (Gaia DR4).

Why this class (docs/review_2026-12-07_third_point.md, trial #37): our two strongest leads, Gaia19dpn
and Gaia20emj, are isolated field K9-M2 dwarfs with grey, year-long dimmings, and the largest
systematic dipper search (Tzanidakis+2025, ZTF) covered Teff 4000-7220 K only, so M dwarfs are
outside it. The alert census only sees events someone alerted on; this reads DR4 summary statistics
for every source.
Rule: the frozen, injection-validated v5 signature (dimming.py; trial #26: recall 0.76 for >= 1 mag,
100-700 d; brightening/null false positives 0.0096) plus a population cut fixed before running:
parallax_over_error > 5, BP-RP > 1.5, M_G (no extinction) > 6.5, |b| > 10 deg.
Sky split into the 48 HEALPix level-1 source_id ranges (async TAP jobs, cached per chunk).
Output: results/rd_dimmers.csv. Usage: python src/rd_dimmers.py [n_chunks]
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from dimming import ADQL, scan_angle_flag
from tap import RESULTS, query

SPAN1 = 2**35 * 4**11  # source_id range of one HEALPix level-1 pixel
POP = """
  AND g.parallax_over_error > 5 AND g.bp_rp > 1.5 AND ABS(g.b) > 10
  AND g.parallax > POWER(10.0, (6.5 - g.phot_g_mean_mag) / 5.0 + 2.0)
"""  # M_G > 6.5 without LOG10: the server evaluates the log on negative parallaxes before other cuts


def chunk(p):
    q = ADQL.format(lo=p * SPAN1, hi=(p + 1) * SPAN1 - 1, skew=1.2, abbe=0.65, rng=0.45) + POP
    t0 = time.time()
    d = query(q, name=f"rd5_hpx1_{p}", mode="async", timeout=3600)
    print(f"  chunk {p}: {len(d)} rows ({time.time() - t0:.0f}s)", flush=True)
    return d


def main(n=48):
    with ThreadPoolExecutor(3) as ex:
        parts = list(ex.map(chunk, range(n)))
    d = pd.concat([x for x in parts if len(x)], ignore_index=True)
    d["spurious"] = scan_angle_flag(d)
    d["abs_g"] = d.gmag + 5 * np.log10(d.parallax / 100.0)
    d.to_csv(RESULTS / "rd_dimmers.csv", index=False)
    k = d[~d.spurious]
    print(f"{len(d)} hits, {len(k)} after scan-angle filter")
    print(k.best_class.fillna("NONE").value_counts().to_string())
    print("DONE")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 48)
