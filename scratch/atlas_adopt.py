"""Adopt our in-flight ATLAS tasks: match each unfinished task's ra/dec to a pool star (< 1") and
write data/atlas/<source_id>.task, so the restarted atlas_batch polls them instead of queueing
duplicates. Tasks that match no pool star, or duplicate an adopted one, are deleted (they only hold
our 8 per-user slots)."""
import sys
sys.path.insert(0, "src")
import numpy as np
import requests
import atlas
import evidence

h = {"Authorization": f"Token {atlas.token()}", "Accept": "application/json"}
pool = evidence.load_pool()
tasks, url = [], f"{atlas.BASE}/queue/"
while url:
    j = requests.get(url, headers=h, timeout=60).json()
    tasks += j.get("results", [])
    url = j.get("next")
print("our tasks:", len(tasks))
seen = set()
for t in tasks:
    if t.get("finishtimestamp"):
        continue
    sep = np.hypot((pool.ra - float(t["ra"])) * np.cos(np.radians(float(t["dec"]))), pool.dec - float(t["dec"])) * 3600
    k = int(np.argmin(sep.to_numpy()))
    sid = int(pool.source_id.iloc[k])
    cached = (atlas.ADIR / f"{sid}.txt").exists()
    if sep.iloc[k] < 1 and sid not in seen and not cached:
        seen.add(sid)
        (atlas.ADIR / f"{sid}.task").write_text(t["url"])
        print("adopted", t["url"][-9:], pool.Name.iloc[k], "started", t.get("starttimestamp"))
    else:
        r = requests.delete(t["url"], headers=h, timeout=60)
        print("deleted", t["url"][-9:], f"sep {sep.iloc[k]:.1f}\"", "cached" if cached else "", r.status_code)
print("DONE")
