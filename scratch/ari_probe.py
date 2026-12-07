"""Why does ARI answer 400 to the DR3 ESP-ELS lookup? Print its error text and the AP tables/columns it has."""
import re
import requests
U = "https://gaia.ari.uni-heidelberg.de/tap/sync"
for q in ["SELECT TOP 1 source_id, classlabel_espels FROM gaiadr3.astrophysical_parameters",
          "SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE 'gaiadr3.astro%'",
          "SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name = 'gaiadr3.astrophysical_parameters' AND column_name LIKE '%els%'"]:
    r = requests.post(U, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=300)
    m = re.findall(r'<INFO name="QUERY_STATUS" value="ERROR">(.*?)</INFO>', r.text, re.S)
    print(f"== {q}\nHTTP {r.status_code}: {(m[0] if m else r.text)[:800]}", flush=True)
print("DONE")
