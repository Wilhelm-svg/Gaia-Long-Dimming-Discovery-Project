"""ATLAS status: our queued tasks, server queue length, newest cached results, and whether
atlas_batch is alive."""
import subprocess
import sys
import time
sys.path.insert(0, "src")
import requests
import atlas

h = {"Authorization": f"Token {atlas.token()}", "Accept": "application/json"}
r = requests.get(f"{atlas.BASE}/queue/", headers=h, timeout=60)
j = r.json()
res = j.get("results", [])
print("our tasks:", j.get("count"), "| finished:", sum(bool(t.get("finishtimestamp")) for t in res),
      "| started:", sum(bool(t.get("starttimestamp")) for t in res))
for t in res[:10]:
    print("  ", t.get("url", "")[-12:], "queued", t.get("timestamp"), "started", t.get("starttimestamp"),
          "finished", t.get("finishtimestamp"), "err", t.get("error_msg"))
s = requests.get(f"{atlas.BASE}/queuestatus/", headers=h, timeout=60)
print("server:", s.text[:300])
fs = sorted(atlas.ADIR.glob("*.txt"), key=lambda p: p.stat().st_mtime)
print("cached ATLAS results:", len(fs), "| newest:", [(p.name, time.ctime(p.stat().st_mtime)) for p in fs[-3:]])
ps = subprocess.run(["powershell", "-NoProfile", "-Command",
                     "Get-CimInstance Win32_Process -Filter \"name='python.exe'\" | ForEach-Object { $_.CommandLine }"],
                    capture_output=True, text=True).stdout
print("python processes:", [l[-50:] for l in ps.splitlines() if l.strip()])
print("DONE")
