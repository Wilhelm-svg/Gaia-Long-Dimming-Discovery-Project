"""Print the SP3-CSV header and column summary for Gaia20dhm's ASAS-SN light curve."""
import io
import pandas as pd
import requests

B = "https://asassn-v3.ifa.hawaii.edu"
x = requests.get(B + "/v3/stars/134067267/lc?aperture=default&band=all&cols=lean&coverage=available"
                 "&error_model=legacy&exclude_quality=0&fields=all&rows=all&format=csv", timeout=120).text
open("data/cache/asassn_Gaia20dhm.csv", "w", encoding="utf-8").write(x)
lines = x.splitlines()
print("\n".join(l for l in lines if l.startswith("#"))[-2500:])
d = pd.read_csv(io.StringIO("\n".join(l for l in lines if not l.startswith("#"))))
print(d.dtypes.to_string())
print(d.head(5).to_string())
for c in d.columns:
    if d[c].dtype == object and d[c].nunique() < 30:
        print(c, d[c].value_counts().to_dict())
print("DONE")
