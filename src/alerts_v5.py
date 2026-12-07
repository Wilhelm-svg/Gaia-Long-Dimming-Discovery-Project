"""Trial #52: 2015-2020 Gaia science alerts never light-curve-scanned (the alerts server is down and only
277 of their 10,856 light curves were cached). DR4 maps every alert to a source_id (bulk CDN
Science_Alerts) and DR4 epoch photometry covers 2014.6-2020.1, so the events are in DR4 itself.
Selection (no new rule): alert source_ids among the frozen v5 dimming hits of the bulk vari_summary scan
(#47, results/v5_vari_summary_hits.csv) with the same gaia_source clauses and scan-angle filter
(cached gaia_source batches of v5_population.py), minus stars already in the census pool.
Output: results/alerts_dimmers.csv for `rd_census.py --pop alerts`. Usage: python src/alerts_v5.py
"""
import glob

import numpy as np
import pandas as pd

from dimming import scan_angle_flag
from tap import CACHE, RESULTS, save_csv


def main():
    a = pd.read_csv(RESULTS / "dr4_alerts_map.csv", dtype={"source_id": "int64"})
    v = pd.read_csv(RESULTS / "v5_vari_summary_hits.csv", dtype={"source_id": "int64"}).rename(columns={
        "num_selected_g_fov": "n_g", "median_mag_g_fov": "g_med", "range_mag_g_fov": "g_range",
        "skewness_mag_g_fov": "g_skew", "abbe_mag_g_fov": "g_abbe", "time_duration_g_fov": "g_span",
        "range_mag_bp": "bp_range", "range_mag_rp": "rp_range"})
    v = v[v.source_id.isin(set(a.source_id))]
    g = pd.concat([pd.read_parquet(f) for f in glob.glob(str(CACHE / "v5pop_gs_*.parquet"))], ignore_index=True)
    d = v.merge(g.drop_duplicates("source_id"), on="source_id", how="inner")
    d = d[(d.ruwe.isna() | (d.ruwe < 1.4)) & (d.ipd_mp <= 5) & (d.gmag < 19.5)
          & (d.p_qso.isna() | (d.p_qso < 0.25)) & (d.p_gal.isna() | (d.p_gal < 0.25))].copy()
    d["spurious"] = scan_angle_flag(d)
    d["abs_g"] = d.gmag + 5 * np.log10(d.parallax.clip(lower=1e-3) / 100.0)
    pool = set()
    for f in glob.glob(str(RESULTS / "alert_census*.csv")):
        if "simbad" in f:
            continue
        try:
            pool |= set(pd.read_csv(f, usecols=["source_id"]).source_id.dropna().astype("int64"))
        except Exception:
            pass
    n0 = len(d)
    d = d[~d.source_id.isin(pool)]
    save_csv(d, RESULTS / "alerts_dimmers.csv")
    k = d[~d.spurious]
    print(f"alerts mapped {a.source_id.nunique()}; v5 hits among them {len(v)}; after gaia_source clauses {n0}; "
          f"not already in the pool {len(d)}; after scan-angle filter {len(k)}")
    print(k.best_class.fillna("NONE").value_counts().head(12).to_string())
    print("DONE")


if __name__ == "__main__":
    main()
