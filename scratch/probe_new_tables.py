"""Schema of gaiadr4.all_source_rvs (the 40M-star RV time-series statistics table, kb/03 §3.1) on ARI,
plus one row, and the columns of all_source_flags that mark NSS membership."""
import requests

ARI = "https://gaia.ari.uni-heidelberg.de/tap/sync"


def q(adql, timeout=300):
    r = requests.get(ARI, timeout=timeout, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql})
    return r.status_code, r.text


for t in ["gaiadr4.all_source_rvs", "gaiadr4.all_source_flags"]:
    s, txt = q(f"SELECT column_name, datatype, description FROM TAP_SCHEMA.columns WHERE table_name = '{t}'")
    lines = txt.splitlines()
    print(f"=== {t} ({s}): {len(lines) - 1} columns", flush=True)
    for l in lines[1:120]:
        print("  ", l[:210])
s, txt = q("SELECT TOP 1 * FROM gaiadr4.all_source_rvs WHERE source_id = 6099341507268272384")
print("row", s, txt[:2500])
print("DONE")
