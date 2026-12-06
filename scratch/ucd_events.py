import sys; sys.path.insert(0, "src")
import pandas as pd
pd.set_option("display.width", 250)
x = pd.read_csv("results/ucd_excursions.csv")
src = pd.read_parquet("data/cache/ucd_src.parquet")
ev = x[x.z <= -10].merge(src[["source_id", "ra", "dec", "l", "b", "ruwe", "bp_rp", "phot_rp_mean_mag"]], on="source_id")
ev["date"] = pd.to_datetime("2010-01-01T00:00") + pd.to_timedelta(ev.t_gaia, unit="D")
cols = ["source_id", "date", "z", "ew", "unc", "med", "n", "n_em", "teff_espucd_x", "parallax", "youthindex_espucd",
        "phot_g_mean_mag", "phot_rp_mean_mag", "ra", "dec", "b", "ruwe", "flaring", "transit_id"]
print(ev[[c for c in cols if c in ev]].to_string())
ev.to_csv("results/ucd_events_z10.csv", index=False)
# Heiter+2026 (arXiv:2612.04247) examples: is their new detection in our list?
print("Heiter new detection 6087055289459376256 in excursions:", (x.source_id == 6087055289459376256).any())
print("DONE")
