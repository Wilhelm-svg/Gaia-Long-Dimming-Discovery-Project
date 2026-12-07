"""Route around the dead Gaia alerts server (gsaweb): the DR4 bulk CDN maps 10,856 science alerts to DR4
source_ids (Science_Alerts/ScienceAlerts). How many alerts have no cached light curve, by alert year?
For those alerted up to early 2020, DR4 epoch photometry (bulk route) covers the event."""
import io
import sys
from pathlib import Path
sys.path.insert(0, "src")
import pandas as pd
import requests

u = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Science_Alerts/ScienceAlerts/data/ScienceAlerts_001.parquet"
f = Path("data/cache/gdr4_science_alerts.parquet")
if not f.exists():
    f.write_bytes(requests.get(u, timeout=300).content)
a = pd.read_parquet(f).drop_duplicates("name")
cached = {p.stem for p in Path("data/alert_lc").glob("*")}
a["cached"] = a.name.isin(cached)
a["year"] = "20" + a.name.str[4:6]
print(f"{len(a)} alerts with a DR4 source_id; cached light curves {int(a.cached.sum())}; example names {list(cached)[:3]}")
print(pd.crosstab(a.year, a.cached).to_string())
a.to_csv("results/dr4_alerts_map.csv", index=False)
print("DONE")
