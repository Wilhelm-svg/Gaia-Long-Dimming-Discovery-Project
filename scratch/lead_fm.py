"""Lead 3401898906303342848 (f(M) 3.4 Msun, P 35.65 d red giant): independent LAMOST spectra/RVs (GAVO DC),
and the DR4 orbit predicted RV at each LAMOST epoch (does an independent spectrograph follow the Gaia orbit?)."""
import io
import numpy as np
import pandas as pd
import requests

RA, DEC = 80.1171, 20.4853
def tap(q):
    r = requests.post("https://dc.g-vo.org/tap/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=180)
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text))

pd.set_option("display.width", 250, "display.max_colwidth", 80)
for t in ["lamost6.ssa_lrs", "lamost6.ssa_mrs"]:
    d = tap(f"SELECT * FROM {t} WHERE 1=CONTAINS(ssa_location, CIRCLE('ICRS', {RA}, {DEC}, {3/3600}))")
    print(f"== {t}: {len(d)} rows")
    if len(d):
        print(d.T.to_string()[:6000])
nss = pd.read_parquet("data/dr4_nss_orbits.parquet")
print(nss[nss.source_id == 3401898906303342848].T.to_string())
print("DONE")
