import pandas as pd
pd.set_option("display.width", 250)
d = pd.read_parquet("data/dimming_n40_s1_skew2.0_abbe0.2_r0.5.parquet")
stars = d[(d["best_class"] != "AGN") & (d["in_vari_agn"] != True)]
cols = ["source_id", "ra", "dec", "gmag", "bp_rp", "plx_snr", "ruwe", "n_g", "g_range",
        "g_skew", "g_abbe", "g_span", "best_class", "in_vari_yso", "in_vari_eclipsing_binary"]
print(len(d), "total;", len(stars), "non-AGN")
print(stars[cols].sort_values("g_range", ascending=False).to_string())
stars.to_parquet("data/dimming_stars_s1.parquet", index=False)
