import io, requests, pandas as pd
for url in ["https://gsaweb.ast.cam.ac.uk/alerts/alerts.csv", "http://gsaweb.ast.cam.ac.uk/alerts/alerts.csv"]:
    try:
        r = requests.get(url, timeout=120); r.raise_for_status(); break
    except Exception as e:
        print(url, "ERR", str(e)[:120])
d = pd.read_csv(io.StringIO(r.text))
d.columns = [c.strip().lstrip("#").strip() for c in d.columns]
d.to_csv("data/gaia_alerts_index.csv", index=False)
print(d.shape); print(d.columns.tolist()); print(d.head(3).to_string())
print("DONE")
