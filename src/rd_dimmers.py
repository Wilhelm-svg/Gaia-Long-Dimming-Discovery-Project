"""All-sky search for one-off dimming events in off-plane main-sequence dwarfs (Gaia DR4).

Population "rd" (trial #37): our two strongest leads, Gaia19dpn and Gaia20emj, are isolated field K9-M2
dwarfs with grey, year-long dimmings, and the largest systematic dipper search (Tzanidakis+2025, ZTF)
covered Teff 4000-7220 K only, so M dwarfs are outside it.
Population "fgk" (trial #47): FGK dwarfs. Tzanidakis+2025 covered them with ZTF only, i.e. Dec > -30 and
2018 onwards; DR4 epoch photometry covers the whole sky over 2014.6-2020.1. Gaia20dhm (G dwarf, Dec -53)
and Gaia23btd are southern leads found outside ZTF.
The alert census only sees events someone alerted on; this reads DR4 summary statistics for every source.
Rule: the frozen, injection-validated v5 signature (dimming.py; trial #26: recall 0.76 for >= 1 mag,
100-700 d; brightening/null false positives 0.0096) plus a population cut fixed before running.
Sky split into HEALPix source_id ranges, cached per chunk ("rd": 48 level-1 async jobs, as first run;
"fgk": 192 level-2 sync queries, because ARI's async queue stalled on 2026-12-07).
Output: results/rd_dimmers.csv or results/fgk_dimmers.csv. Usage: python src/rd_dimmers.py [n_chunks] [rd|fgk]
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from dimming import ADQL, scan_angle_flag
from tap import RESULTS, query, save_csv

SPAN1 = 2**35 * 4**11  # source_id range of one HEALPix level-1 pixel
# M_G cuts are written without LOG10: the server evaluates the log on negative parallaxes before other cuts
POPS = {
    "rd": dict(n=48, span=SPAN1, mode="async", prefix="rd5_hpx1", pop="""
  AND g.parallax_over_error > 5 AND g.bp_rp > 1.5 AND ABS(g.b) > 10
  AND g.parallax > POWER(10.0, (6.5 - g.phot_g_mean_mag) / 5.0 + 2.0)
"""),
    "fgk": dict(n=192, span=SPAN1 // 4, mode="sync", prefix="fgk5_hpx2", pop="""
  AND g.parallax_over_error > 5 AND g.bp_rp > 0.5 AND g.bp_rp <= 1.5 AND ABS(g.b) > 10
  AND g.parallax > POWER(10.0, (3.5 - g.phot_g_mean_mag) / 5.0 + 2.0)
"""),
}


def chunk(p, cfg):
    q = ADQL.format(lo=p * cfg["span"], hi=(p + 1) * cfg["span"] - 1, skew=1.2, abbe=0.65, rng=0.45) + cfg["pop"]
    t0 = time.time()
    try:
        d = query(q, name=f"{cfg['prefix']}_{p}", mode=cfg["mode"], timeout=3600 if cfg["mode"] == "async" else 600)
    except Exception as e:  # keep going; a rerun fills the gaps from the cache
        print(f"  chunk {p}: FAILED {str(e)[:100]}", flush=True)
        return pd.DataFrame()
    print(f"  chunk {p}: {len(d)} rows ({time.time() - t0:.0f}s)", flush=True)
    return d


def main(n=None, pop="rd"):
    cfg = POPS[pop]
    with ThreadPoolExecutor(3) as ex:
        parts = list(ex.map(lambda p: chunk(p, cfg), range(n or cfg["n"])))
    d = pd.concat([x for x in parts if len(x)], ignore_index=True)
    d["spurious"] = scan_angle_flag(d)
    d["abs_g"] = d.gmag + 5 * np.log10(d.parallax / 100.0)
    save_csv(d, RESULTS / f"{pop}_dimmers.csv")
    k = d[~d.spurious]
    print(f"{len(d)} hits, {len(k)} after scan-angle filter")
    print(k.best_class.fillna("NONE").value_counts().to_string())
    print("DONE")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(int(a[0]) if a and a[0] != "0" else None, a[1] if len(a) > 1 else "rd")
