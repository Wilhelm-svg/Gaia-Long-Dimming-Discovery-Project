"""Print ARI's full error text for the #44 control query (HTTP 500 diagnosis)."""
import sys
sys.path.insert(0, "src")
import requests
import rv_anomalies as rv

ids = ",".join(str(v) for v in rv.CONTROLS.values())
for name, w in [("all", f"r.source_id IN ({ids})"), ("cut", f"r.source_id IN ({ids}) AND " + rv.RV_CUTS)]:
    r = requests.get("https://gaia.ari.uni-heidelberg.de/tap/sync", timeout=300,
                     params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": rv.SELECT.format(where=w)})
    print(name, r.status_code, r.text[:1500], flush=True)
print("DONE")
