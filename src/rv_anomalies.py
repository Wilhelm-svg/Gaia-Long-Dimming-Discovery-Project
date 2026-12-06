"""Trial #44: large-amplitude RV variables with no explanation in Gaia DR4 (no NSS solution, photometrically
not variable, astrometrically single). Pre-registered cuts in docs/trial_log.md #44.

Run on the ARI mirror (ESA TAP returns 503); 192 HEALPix level-2 source_id chunks, cached per chunk, split
further on timeouts.
Controls: Gaia BH1 and BH2 are queried with the same RV cuts but without the NSS veto (R0).
Output: results/rv_anomalies.csv. Usage: python src/rv_anomalies.py [n_chunks]
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from tap import CACHE, RESULTS, query, save_csv

SPAN1 = 2**35 * 4**11
# Trial #44a (revised after R0, before any candidate was seen): G_RVS < 13 (BH1 has 12.83) and amplitude
# > 40 km/s (BH2 has 45.5). On ARI rv_assumed_sb2 is boolean (filtered locally) and gaia_source.ruwe is
# null for both controls, so RUWE is applied only where present.
RV_CUTS = """
  r.external_apparent_grvs < 13 AND r.rv_nb_stat_transits_robust >= 15 AND r.rv_chisq_pvalue < 0.0000000001
  AND r.rv_amplitude_robust > 40 AND r.rv_amplitude_robust > 10 * r.rv_mean_of_errors_robust
  AND (r.fraction_double_lined < 0.1 OR r.fraction_double_lined IS NULL)
  AND (r.fraction_emission_lines < 0.1 OR r.fraction_emission_lines IS NULL)
  AND (g.ruwe IS NULL OR g.ruwe < 1.4) AND g.parallax_over_error > 5
"""
SELECT = """
SELECT r.source_id, g.ra, g.dec, g.l, g.b, g.phot_g_mean_mag AS gmag, g.bp_rp, g.parallax, g.parallax_over_error AS plx_snr,
       g.ruwe, r.external_apparent_grvs AS grvs, r.rv_nb_stat_transits_robust AS n_rv, r.rv_amplitude_robust AS rv_amp,
       r.rv_mean_of_errors_robust AS rv_err, r.rv_chisq_pvalue AS rv_p, r.rv_median_robust AS rv_med,
       r.rv_std_dev_robust AS rv_sd, r.rv_time_duration AS rv_span, r.rv_skewness, r.rv_abbe_value AS rv_abbe,
       r.vbroad, r.rv_template_teff AS t_teff, r.rv_template_logg AS t_logg, r.fraction_double_lined AS f_dl,
       r.scan_angle_signal_significance AS sa_sig, r.rv_assumed_sb2 AS sb2, f.non_single_star AS nss,
       f.phot_variable_flag AS pvar
FROM gaiadr4.all_source_rvs AS r
JOIN gaiadr4.gaia_source AS g ON g.source_id = r.source_id
JOIN gaiadr4.all_source_flags AS f ON f.source_id = r.source_id
WHERE {where}
"""
CONTROLS = {"Gaia BH1": 4373465352415301632, "Gaia BH2": 5870569352746779008}


SPAN2 = SPAN1 // 4  # HEALPix level 2: 192 chunks. ARI's async queue held jobs QUEUED for minutes on
# 2026-12-07 while sync answered in seconds, so small sync queries are used.
# Trial #44c: G_RVS <= 12. Lobel+2026 (arXiv 2612.02866 §2.4.1) document template-mismatch RV artefacts and
# spurious robust-amplitude shoulders at +-200-300 km/s for fainter stars, with a sharp change at G_RVS = 12
# (improved template assignment brighter than 12). In the first 6 chunks, 96% of the G_RVS < 13 rows were
# fainter than 12 (median amplitude 187 km/s, 57% with |skew| > 3). BH1 (12.83) is lost; BH2 (11.14) stays.
GRVS_MAX = 12.0
NOT_EXPLAINED = " AND (f.non_single_star = 0 OR f.non_single_star IS NULL) AND (f.phot_variable_flag IS NULL OR f.phot_variable_flag <> 'VARIABLE')"


def _range(lo, hi, name, depth=0):
    """Query one source_id range; on failure (ARI read timeouts on dense chunks) split it in 4, twice at most."""
    w = f"r.source_id BETWEEN {lo} AND {hi} AND r.external_apparent_grvs <= {GRVS_MAX} AND " + RV_CUTS + NOT_EXPLAINED
    try:
        return query(SELECT.format(where=w), name=name, mode="sync", timeout=600, retries=2)
    except Exception as e:
        if depth >= 2:
            print(f"  {name}: FAILED {str(e)[:100]}", flush=True)
            return pd.DataFrame()
        step = (hi - lo + 1) // 4
        return pd.concat([_range(lo + k * step, lo + (k + 1) * step - 1, f"{name}_{k}", depth + 1) for k in range(4)],
                         ignore_index=True)


def chunk(p):
    t0 = time.time()
    old = CACHE / f"rv44_hpx2_{p}.parquet"  # G_RVS < 13 results from the first run: filter locally
    if old.exists():
        d = pd.read_parquet(old)
        d = d[d.grvs <= GRVS_MAX]
    else:
        d = _range(p * SPAN2, (p + 1) * SPAN2 - 1, f"rv44c_hpx2_{p}")
    print(f"  chunk {p}: {len(d)} rows ({time.time() - t0:.0f}s)", flush=True)
    return d


def controls():
    ids = ",".join(str(v) for v in CONTROLS.values())
    allc = query(SELECT.format(where=f"r.source_id IN ({ids})"), name="rv44_controls_all")
    cut = query(SELECT.format(where=f"r.source_id IN ({ids}) AND r.external_apparent_grvs <= {GRVS_MAX} AND " + RV_CUTS),
                name="rv44c_controls_cut")
    for k, v in CONTROLS.items():
        a = allc[allc.source_id == v]
        print(f"R0 {k}: passes RV cuts = {v in set(cut.source_id)}; values:",
              a[["grvs", "n_rv", "rv_amp", "rv_err", "rv_p", "f_dl", "ruwe", "plx_snr", "nss", "pvar"]].to_dict("records"))


def main(n=192):
    controls()
    with ThreadPoolExecutor(3) as ex:
        parts = list(ex.map(chunk, range(n)))
    d = pd.concat([x for x in parts if len(x)], ignore_index=True)
    d = d[~d.sb2.astype(str).str.lower().isin(["true", "1", "t"])]  # single-lined only
    d["abs_g"] = d.gmag + 5 * pd.Series(d.parallax / 100.0).apply(lambda x: __import__("math").log10(x))
    save_csv(d, RESULTS / "rv_anomalies.csv")
    print(f"{len(d)} candidates; rv_amp quantiles {d.rv_amp.quantile([.5, .9, .99]).round(0).to_dict()}")
    print("DONE")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 192)
