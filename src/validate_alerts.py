"""Track B validation V1 (pre-registered, trial_log #23): end-to-end recall on Gaia alert dimmers.

Test set: Gaia Science Alerts (data/gaia_alerts_index.csv, from gsaweb.ast.cam.ac.uk/alerts/alerts.csv)
inside the DR4 window, fading by >= 1 mag below the historic mean, historic mag < 19, comment says
fade/dim/dip/decline/drop, and not SN/QSO/AGN/CV/nova/microlensing. Matched to DR4 via
gaiadr4.science_alerts (exact alert name -> source_id), then the frozen v3 cuts are applied.
Output: results/validation_v1.csv with the pass/fail of each cut per object.
"""
import numpy as np
import pandas as pd

from dim_select import class_keep
from dimming import scan_angle_flag
from tap import DATA, RESULTS, query

FADE_WORDS = r"\bfad|\bdim|\bdip|declin|\bdrop"
EXCLUDE = r"SN|supernova|QSO|quasar|AGN|blazar|\bCV\b|cataclysmic|nova|microlens|dwarf nova|Ia\b|II\b|galaxy"


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def main():
    a = pd.read_csv(DATA / "gaia_alerts_index.csv")
    a["Date"] = pd.to_datetime(a["Date"], errors="coerce")
    m = (a.Date >= "2014-07-25") & (a.Date <= "2020-01-20") & (a.AlertMag - a.HistoricMag >= 1.0) \
        & (a.HistoricMag < 19) & a.Comment.fillna("").str.contains(FADE_WORDS, case=False, regex=True) \
        & ~a.Comment.fillna("").str.contains(EXCLUDE, case=False, regex=True) \
        & ~a.Class.fillna("").str.contains(EXCLUDE, case=False, regex=True)
    t = a[m].copy()
    print(f"alerts {len(a)} -> test set {len(t)}")
    # Positional match within 1" (as pre-registered). The first run joined on gaiadr4.science_alerts names,
    # but 100/101 of those alert source_ids are absent from gaia_source (diagnosed 2026-12-06), so that was a
    # harness defect, not a pipeline miss. Brightest DR4 source within 1" is taken.
    t = t.reset_index(drop=True)
    parts = []
    for i in range(0, len(t), 25):
        c = t.iloc[i:i + 25]
        circ = " OR ".join(f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.RaDeg},{r.DecDeg},{1 / 3600}))"
                           for r in c.itertuples())
        parts.append(query(f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE {circ}",
                           name=f"valv1_pos_{i:03d}"))
    g = pd.concat(parts, ignore_index=True)
    sid = []
    for r in t.itertuples():
        sep = np.hypot((g.ra - r.RaDeg) * np.cos(np.radians(r.DecDeg)), g.dec - r.DecDeg) * 3600
        m1 = g[sep < 1.0]
        sid.append(int(m1.sort_values("phot_g_mean_mag").source_id.iloc[0]) if len(m1) else None)
    t["source_id"] = pd.array(sid, dtype="Int64")
    print("matched to a DR4 source within 1 arcsec:", int(t.source_id.notna().sum()))
    t = t[t.source_id.notna()].copy()
    t["source_id"] = t.source_id.astype("int64")
    ids = ",".join(str(i) for i in t.source_id)
    q = f"""SELECT g.source_id, g.phot_g_mean_mag AS gmag, g.ruwe, g.ipd_frac_multi_peak AS ipd_mp,
        g.classprob_dsc_combmod_quasar AS p_qso, g.classprob_dsc_combmod_galaxy AS p_gal,
        g.phot_variable_best_class AS best_class,
        v.num_selected_g_fov AS n_g, v.range_mag_g_fov AS g_range, v.skewness_mag_g_fov AS g_skew,
        v.abbe_mag_g_fov AS g_abbe, v.in_vari_agn, v.in_vari_long_period_variable,
        s.phot_g_scanangle_sig24 AS sig24, s.astro_scanangle_sig35 AS sig35
        FROM gaiadr4.gaia_source AS g LEFT OUTER JOIN gaiadr4.vari_summary AS v ON v.source_id = g.source_id
        LEFT OUTER JOIN gaiadr4.spurious_signal AS s ON s.source_id = g.source_id
        WHERE g.source_id IN ({ids})"""
    d = t.merge(query(q, name="valv1_stats"), on="source_id", how="left")
    c = {
        "in_vari_summary": d.n_g.notna(),
        "n_g>=40": d.n_g >= 40,
        "range>0.45": d.g_range > 0.45,
        "dim_signature": ((d.g_skew > 1.5) & (d.g_abbe < 0.65)) | ((d.g_abbe < 0.05) & (d.g_range > 1.0)),
        "ruwe": d.ruwe.isna() | (d.ruwe < 1.4),
        "ipd_mp<=5": d.ipd_mp <= 5,
        "G<19.5": d.gmag < 19.5,
        "extgal": (d.p_qso.fillna(0) < 0.25) & (d.p_gal.fillna(0) < 0.25) & (d.in_vari_agn.astype(str) != "true"),
        "scan_angle_ok": ~pd.Series(scan_angle_flag(d), index=d.index).astype(bool),
        "class_keep": class_keep(d.assign(in_vari_long_period_variable=d.in_vari_long_period_variable.fillna("false"))),
    }
    for k, v in c.items():
        d[k] = v.fillna(False).astype(bool)
    d["passes"] = pd.DataFrame({k: d[k] for k in c}).all(axis=1)
    d.to_csv(RESULTS / "validation_v1.csv", index=False)
    k, n = int(d.passes.sum()), len(d)
    lo, hi = wilson(k, n)
    print(f"V1 recall = {k}/{n} = {k / max(n, 1):.2f} (95% CI {lo:.2f}-{hi:.2f}) -> {'PASS' if n and k / n >= 0.5 else 'FAIL'}")
    print("first failing cut per miss:")
    first = d[~d.passes].apply(lambda r: next(kk for kk in c if not r[kk]), axis=1)
    print(first.value_counts().to_string())
    pd.set_option("display.width", 250)
    print(d[["Name", "Date", "HistoricMag", "AlertMag", "Comment", "best_class", "g_range", "g_skew", "g_abbe", "passes"]]
          .to_string(max_colwidth=60))
    print("DONE")


if __name__ == "__main__":
    main()
