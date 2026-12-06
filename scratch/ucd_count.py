import sys; sys.path.insert(0, "src")
from tap import query
import pandas as pd; pd.set_option("display.width", 220)
d = query("SELECT COUNT(*) AS n_rows, COUNT(DISTINCT source_id) AS n_src FROM gaiadr4.ap_xp_epoch",
          name="ucd_epoch_count", mode="async", timeout=900)
print(d)
s = query("SELECT TOP 2000 * FROM gaiadr4.ap_xp_epoch", name="ucd_epoch_top2000")
print(s.describe().T.to_string())
print(s.flags_espucd.value_counts().head(10))
print(s.groupby("source_id").size().describe())
print("DONE")
