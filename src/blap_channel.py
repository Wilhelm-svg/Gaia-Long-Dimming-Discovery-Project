"""Trial #46b: Gaia DR4 sources classified BLAP (blue large-amplitude pulsator) by the DR4 supervised
classifier (a class new in DR4, Chornay+2026 arXiv 2612.02893 §3.3), and which of them are not yet known.
Pre-registered in docs/trial_log.md #46b.

Controls: the 94 SIMBAD BLAPs (results/blap_controls.csv): the DR4 classifier labels 30 of the 41 with a
fast short-timescale row BLAP (scratch/blap_quality.py); literature BLAPs were in its training set, so this
measures recall on training-like objects, not purity.
Output: results/blap_dr4.csv (all DR4 BLAP-class sources + SIMBAD 2" match + short-timescale frequency).
Usage: python src/blap_channel.py
"""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from sts_channel import SPAN0, simbad
from tap import RESULTS, query, save_csv

SELECT = """
SELECT c.source_id, c.classifier_best_class_prob AS p_class, c.prob_blap, c.prob_sdb, c.prob_wd, c.prob_dsct_sxphe,
       c.prob_s, c.used_in_training, g.ra, g.dec, g.l, g.b, g.phot_g_mean_mag AS gmag, g.bp_rp, g.parallax,
       g.parallax_over_error AS plx_snr, g.ruwe, g.ipd_frac_multi_peak AS ipd_mp,
       s.frequency, s.amplitude_estimate AS amp, s.number_of_fov_transits AS nfov
FROM gaiadr4.vari_classifier_result AS c
JOIN gaiadr4.gaia_source AS g ON g.source_id = c.source_id
LEFT OUTER JOIN gaiadr4.vari_short_timescale AS s ON s.source_id = c.source_id
WHERE c.source_id BETWEEN {lo} AND {hi} AND c.classifier_best_class_name = 'BLAP'
"""


def chunk(p):
    try:
        d = query(SELECT.format(lo=p * SPAN0, hi=(p + 1) * SPAN0 - 1), name=f"blap46b_hpx0_{p}", timeout=900, retries=2)
    except Exception as e:
        print(f"  chunk {p}: FAILED {str(e)[:100]}", flush=True)
        return pd.DataFrame()
    print(f"  chunk {p}: {len(d)} rows", flush=True)
    return d


def main():
    with ThreadPoolExecutor(3) as ex:
        parts = list(ex.map(chunk, range(12)))
    d = pd.concat([x for x in parts if len(x)], ignore_index=True)
    d["abs_g"] = np.where(d.plx_snr > 5, d.gmag + 5 * np.log10(d.parallax.clip(lower=1e-3) / 100), np.nan)
    ctl = pd.read_csv(RESULTS / "blap_controls.csv", dtype={"source_id": "Int64"})
    known = set(ctl.source_id.dropna().astype("int64"))
    print(f"{len(d)} DR4 BLAP-class sources; SIMBAD BLAP controls among them: {len(known & set(d.source_id))} of {len(known)}")
    print(f"used_in_training: {d.used_in_training.astype(str).value_counts().to_dict()}")
    d = simbad(d)
    save_csv(d, RESULTS / "blap_dr4.csv")
    print("SIMBAD otype:", d.simbad_otype.fillna("NOT_IN_SIMBAD").value_counts().head(20).to_dict())
    new = d[d.simbad_id.isna()]
    print(f"not in SIMBAD: {len(new)}; with an STS row: {new.frequency.notna().sum()}; Dec > -28 (ZTF): {(new.dec > -28).sum()}")
    print("G:", pd.cut(new.gmag, [0, 15, 16, 17, 18, 19, 21]).value_counts().sort_index().to_dict())
    print("|b|:", pd.cut(new.b.abs(), [0, 5, 10, 20, 90]).value_counts().sort_index().to_dict())
    cols = ["source_id", "gmag", "bp_rp", "abs_g", "l", "b", "p_class", "prob_blap", "prob_sdb", "prob_dsct_sxphe",
            "frequency", "amp", "ruwe", "ipd_mp"]
    pd.set_option("display.width", 250)
    print(new.sort_values("p_class", ascending=False)[cols].head(60).round(3).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
