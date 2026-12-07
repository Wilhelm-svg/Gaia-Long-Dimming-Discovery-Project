"""Trials #46b/#48: Gaia DR4 sources that the DR4 supervised classifier (Chornay+2026, arXiv 2612.02893) puts
in rare classes, and which of them are not yet in SIMBAD. Pre-registered in docs/trial_log.md #46b and #48.

BLAP is new in DR4 (§3.3). The same scan of vari_classifier_result costs no more for several classes, so the
other rare classes without a dedicated DPAC paper are included: RCB (R CrB stars), SDOR (S Dor / LBV), WR,
ZZLEP, N (novae), RV (RV Tauri), SDB (pulsating hot subdwarfs), WD (pulsating white dwarfs), ACYG (alpha Cyg).
Controls (BLAP): the 94 SIMBAD BLAPs (results/blap_controls.csv); literature objects were in the training set,
so this measures recall on training-like objects, not purity.
Output: results/rare_dr4.csv (all rows, SIMBAD 2" match, short-timescale frequency) and results/blap_dr4.csv.
Usage: python src/blap_channel.py
"""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from sts_channel import SPAN0, simbad
from tap import RESULTS, query, save_csv

CLASSES = ["BLAP", "RCB", "SDOR", "WR", "ZZLEP", "N", "RV", "SDB", "WD", "ACYG"]
SELECT = """
SELECT c.source_id, c.classifier_best_class_name AS cls, c.classifier_best_class_prob AS p_class, c.prob_blap,
       c.prob_sdb, c.prob_wd, c.prob_dsct_sxphe, c.prob_s, c.used_in_training,
       g.ra, g.dec, g.l, g.b, g.phot_g_mean_mag AS gmag, g.bp_rp, g.parallax,
       g.parallax_over_error AS plx_snr, g.ruwe, g.ipd_frac_multi_peak AS ipd_mp,
       s.frequency, s.amplitude_estimate AS amp, s.number_of_fov_transits AS nfov
FROM gaiadr4.vari_classifier_result AS c
JOIN gaiadr4.gaia_source AS g ON g.source_id = c.source_id
LEFT OUTER JOIN gaiadr4.vari_short_timescale AS s ON s.source_id = c.source_id
WHERE c.source_id BETWEEN {lo} AND {hi} AND c.classifier_best_class_name IN ({cls})
"""
SPAN1 = SPAN0 // 4


def chunk(p):
    """Level-1 HEALPix chunk p (48 in all): 10 of 12 base-pixel queries timed out on ARI after 900 s."""
    q = SELECT.format(lo=p * SPAN1, hi=(p + 1) * SPAN1 - 1, cls=",".join(f"'{c}'" for c in CLASSES))
    try:
        d = query(q, name=f"rare48_hpx1_{p}", timeout=900, retries=3)
    except Exception as e:
        print(f"  chunk {p}: FAILED {str(e)[:100]}", flush=True)
        return pd.DataFrame()
    print(f"  chunk {p}: {len(d)} rows", flush=True)
    return d


GS = """SELECT source_id, ra, dec, l, b, phot_g_mean_mag AS gmag, bp_rp, parallax, parallax_over_error AS plx_snr,
       ruwe, ipd_frac_multi_peak AS ipd_mp FROM gaiadr4.gaia_source WHERE source_id IN ({ids})"""


def from_bulk():
    """Rows from the bulk-CDN classifier scan (src/rare_scan.py), with gaia_source columns from ARI by
    source_id (primary key: fast) and short-timescale frequencies from a bulk scan of VariShortTimescale."""
    import gaia_bulk
    c = pd.read_csv(RESULTS / "rare_classifier_bulk.csv", dtype={"source_id": "int64"}).rename(
        columns={"classifier_best_class_name": "cls", "classifier_best_class_prob": "p_class"}).drop_duplicates("source_id")
    ids = c.source_id.tolist()
    batches = [ids[i:i + 500] for i in range(0, len(ids), 500)]
    with ThreadPoolExecutor(3) as ex:
        g = pd.concat(ex.map(lambda kb: query(GS.format(ids=",".join(map(str, kb[1]))), name=f"rare48_gs_{kb[0]}"),
                             enumerate(batches)), ignore_index=True)
    blap = set(c[c.cls == "BLAP"].source_id)
    s = gaia_bulk.scan("vari_sts", ["source_id", "frequency", "amplitude_estimate", "number_of_fov_transits"],
                       lambda t: t.source_id.isin(blap), "sts_blap").rename(
        columns={"amplitude_estimate": "amp", "number_of_fov_transits": "nfov"})
    return c.merge(g, on="source_id", how="left").merge(s, on="source_id", how="left")


def main(bulk=True):
    if bulk:
        d = from_bulk()
    else:
        with ThreadPoolExecutor(2) as ex:
            parts = list(ex.map(chunk, range(48)))
        d = pd.concat([x for x in parts if len(x)], ignore_index=True)
    d["abs_g"] = np.where(d.plx_snr > 5, d.gmag + 5 * np.log10(d.parallax.clip(lower=1e-3) / 100), np.nan)
    ctl = pd.read_csv(RESULTS / "blap_controls.csv", dtype={"source_id": "Int64"})
    known = set(ctl.source_id.dropna().astype("int64"))
    blap = d[d.cls == "BLAP"]
    print(f"{len(d)} rare-class rows; BLAP {len(blap)}; SIMBAD BLAP controls labelled BLAP: "
          f"{len(known & set(blap.source_id))} of {len(known)}")
    print("rows per class:", d.cls.value_counts().to_dict(), flush=True)
    # SIMBAD cone batches cost ~1 query per 40 stars; the WD class alone is ~30k rows (8-file test: 139 of
    # 169), so it is counted but not matched here
    d = simbad(d[d.cls != "WD"])
    save_csv(d, RESULTS / "rare_dr4.csv")
    save_csv(d[d.cls == "BLAP"], RESULTS / "blap_dr4.csv")
    d["in_simbad"] = d.simbad_id.notna()
    print(pd.crosstab(d.cls, d.in_simbad, margins=True).to_string())
    print("p_class > 0.8, not in SIMBAD:", d[~d.in_simbad & (d.p_class > 0.8)].cls.value_counts().to_dict())
    for c in [x for x in CLASSES if x != "WD"]:
        s = d[d.cls == c].simbad_otype.fillna("NOT_IN_SIMBAD").value_counts().head(6).to_dict()
        print(f"  {c}: {s}")
    print("DONE")


if __name__ == "__main__":
    import sys
    main(bulk="--ari" not in sys.argv)
