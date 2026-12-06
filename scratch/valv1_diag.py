import sys; sys.path.insert(0, "src")
import pandas as pd
from tap import query
d = pd.read_csv("results/validation_v1.csv")
miss = d[~d.in_vari_summary]
print("misses without vari_summary:", len(miss), " of which gmag present (in gaia_source):", int(miss.gmag.notna().sum()))
ids = ",".join(str(int(i)) for i in miss.source_id)
f = query(f"SELECT source_id, phot_variable_flag, phot_g_n_obs, has_epoch_photometry, phot_variable_best_class "
          f"FROM gaiadr4.gaia_source WHERE source_id IN ({ids})", name="valv1_miss_flags", retries=2)
print(f.drop(columns="source_id").astype(str).value_counts().head(15).to_string())
# alert source ids may be DR4 'mixed-in' ids
m = query(f"SELECT * FROM gaiadr4.alerts_mixedin_sourceids WHERE source_id IN ({ids})", name="valv1_mixedin", retries=2) if True else None
print("in alerts_mixedin_sourceids:", len(m)); print(m.head().to_string())
print("DONE")
