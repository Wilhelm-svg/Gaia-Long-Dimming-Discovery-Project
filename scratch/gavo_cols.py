import io
import requests
import pandas as pd
U = "https://dc.g-vo.org/tap/sync"
for t in ("lamost5.data", "lamost6.ssa_mrs", "lamost6.ssa_lrs", "rave.main"):
    q = f"SELECT column_name, unit, description FROM TAP_SCHEMA.columns WHERE table_name = '{t}'"
    r = requests.post(U, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=120)
    d = pd.read_csv(io.StringIO(r.text))
    d["description"] = d.description.astype(str).str.replace("\n", " ").str[:70]
    print(f"\n== {t}")
    print(d.to_string(index=False))
print("DONE")
