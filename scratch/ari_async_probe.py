"""Is ARI's async endpoint usable for the #44 chunk query? Submit chunk 0 by hand and print job phase
every 15 s for up to 10 min (the tap.query async path prints nothing until it finishes)."""
import sys
import time
sys.path.insert(0, "src")
import requests
import rv_anomalies as rv

svc = "https://gaia.ari.uni-heidelberg.de/tap"
w = f"r.source_id BETWEEN 0 AND {rv.SPAN1 - 1} AND " + rv.RV_CUTS + \
    " AND (f.non_single_star = 0 OR f.non_single_star IS NULL) AND (f.phot_variable_flag IS NULL OR f.phot_variable_flag <> 'VARIABLE')"
r = requests.post(f"{svc}/async", timeout=60, allow_redirects=False,
                  data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "PHASE": "RUN", "QUERY": rv.SELECT.format(where=w)})
print("submit", r.status_code, r.headers.get("Location"), r.text[:300], flush=True)
job = r.headers.get("Location") or r.url
t0 = time.time()
while time.time() - t0 < 600:
    ph = requests.get(f"{job}/phase", timeout=60).text.strip()
    print(f"{time.time() - t0:.0f}s phase {ph}", flush=True)
    if ph in ("COMPLETED", "ERROR", "ABORTED"):
        print(requests.get(f"{job}/results/result" if ph == "COMPLETED" else f"{job}/error", timeout=120).text[:800])
        break
    time.sleep(15)
print("DONE")
