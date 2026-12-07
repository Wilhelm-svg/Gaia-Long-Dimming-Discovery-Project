"""Trial #47 step 2: complete the v5 rule for the bulk vari_summary hits (results/v5_vari_summary_hits.csv)
with the gaia_source clauses of dimming.ADQL and the scan-angle filter, then cut the FGK-dwarf population of
#47 (parallax_over_error > 5, 0.5 < BP-RP <= 1.5, M_G > 3.5, |b| > 10). gaia_source and spurious_signal are
read from ARI by source_id lists (primary-key lookups).
Output: results/fgk_dimmers.csv in the format rd_census.py expects. Usage: python src/v5_population.py
"""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from dimming import scan_angle_flag
from tap import RESULTS, query, save_csv

GS = """SELECT g.source_id, g.ra, g.dec, g.l, g.b, g.phot_g_mean_mag AS gmag, g.bp_rp, g.parallax,
  g.parallax_over_error AS plx_snr, g.ruwe, g.ipd_frac_multi_peak AS ipd_mp, g.phot_variable_best_class AS best_class,
  g.classprob_dsc_combmod_quasar AS p_qso, g.classprob_dsc_combmod_galaxy AS p_gal,
  s.phot_g_scanangle_sig24 AS sig24, s.astro_scanangle_sig35 AS sig35
FROM gaiadr4.gaia_source AS g LEFT OUTER JOIN gaiadr4.spurious_signal AS s ON s.source_id = g.source_id
WHERE g.source_id IN ({ids})"""


def main():
    v = pd.read_csv(RESULTS / "v5_vari_summary_hits.csv", dtype={"source_id": "int64"}).rename(columns={
        "num_selected_g_fov": "n_g", "median_mag_g_fov": "g_med", "range_mag_g_fov": "g_range",
        "skewness_mag_g_fov": "g_skew", "abbe_mag_g_fov": "g_abbe", "time_duration_g_fov": "g_span",
        "range_mag_bp": "bp_range", "range_mag_rp": "rp_range"})
    ids = v.source_id.tolist()
    batches = list(enumerate(ids[i:i + 500] for i in range(0, len(ids), 500)))
    print(f"{len(v):,} v5 vari_summary hits; {len(batches)} gaia_source batches", flush=True)

    def get(kb):
        try:
            return query(GS.format(ids=",".join(map(str, kb[1]))), name=f"v5pop_gs_{kb[0]}", timeout=600)
        except Exception as e:
            print(f"  batch {kb[0]}: FAILED {str(e)[:80]}", flush=True)
            return pd.DataFrame()

    with ThreadPoolExecutor(3) as ex:
        g = pd.concat(list(ex.map(get, batches)), ignore_index=True)
    d = v.merge(g, on="source_id", how="inner")
    d = d[(d.ruwe.isna() | (d.ruwe < 1.4)) & (d.ipd_mp <= 5) & (d.gmag < 19.5)
          & (d.p_qso.isna() | (d.p_qso < 0.25)) & (d.p_gal.isna() | (d.p_gal < 0.25))].copy()
    d["spurious"] = scan_angle_flag(d)
    d["abs_g"] = d.gmag + 5 * np.log10(d.parallax.clip(lower=1e-3) / 100.0)
    print(f"after the gaia_source clauses: {len(d):,}; scan-angle spurious {int(d.spurious.sum()):,}")
    f = d[(d.plx_snr > 5) & (d.bp_rp > 0.5) & (d.bp_rp <= 1.5) & (d.abs_g > 3.5) & (d.b.abs() > 10)]
    save_csv(f, RESULTS / "fgk_dimmers.csv")
    k = f[~f.spurious]
    print(f"FGK-dwarf population (#47): {len(f):,} hits, {len(k):,} after the scan-angle filter")
    print(k.best_class.fillna("NONE").value_counts().head(12).to_string())
    print("R0 Gaia20dhm (5923890272191591680) in vari_summary hits:", 5923890272191591680 in set(v.source_id),
          "| after gaia_source clauses:", 5923890272191591680 in set(d.source_id))
    print("DONE")


if __name__ == "__main__":
    main()
