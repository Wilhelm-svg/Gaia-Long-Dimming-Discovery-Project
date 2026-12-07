"""Trial #47 unblocked: the frozen v5 dimming signature (dimming.py, trial #26) applied to every row of
DR4 vari_summary from the bulk CDN, instead of 192 ARI queries that each took ~600 s (a full scan each).
Only the vari_summary part of the rule can be applied here; the gaia_source part (RUWE, IPD, G, quasar
probabilities, population cuts) and the scan-angle filter are applied afterwards by source_id.
Output: results/v5_vari_summary_hits.csv. Usage: python src/v5_scan.py [n_files]
"""
import sys

import gaia_bulk
from tap import RESULTS, save_csv

COLS = ["source_id", "num_selected_g_fov", "median_mag_g_fov", "range_mag_g_fov", "skewness_mag_g_fov",
        "abbe_mag_g_fov", "time_duration_g_fov", "range_mag_bp", "range_mag_rp", "in_vari_yso",
        "in_vari_eclipsing_binary", "in_vari_long_period_variable", "in_vari_agn"]


def keep(t):  # identical to the vari_summary clauses of dimming.ADQL (n >= 40, range > 0.45, skew > 1.2, Abbe < 0.65)
    agn = t.in_vari_agn.astype(str).str.lower().isin(["true", "1"])
    return ((t.num_selected_g_fov >= 40) & (t.range_mag_g_fov > 0.45) & (t.skewness_mag_g_fov > 1.2)
            & (t.abbe_mag_g_fov < 0.65) & ~agn)


def main(limit=None):
    fl = gaia_bulk.file_list("vari_summary")
    print(f"{len(fl)} files, {sum(s for _, s in fl) / 1e9:.1f} GB in total", flush=True)
    d = gaia_bulk.scan("vari_summary", COLS, keep, "v5", limit=limit)
    save_csv(d, RESULTS / ("v5_vari_summary_hits.csv" if limit is None else "v5_vari_summary_hits_test.csv"))
    print(f"{len(d):,} v5 hits (vari_summary part of the rule)")
    print("DONE")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
