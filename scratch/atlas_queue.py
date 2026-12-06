import sys
import requests
sys.path.insert(0, "src")
import atlas
h = {"Authorization": f"Token {atlas.token()}", "Accept": "application/json"}
print(requests.get(f"{atlas.BASE}/queuepositions.json", headers=h, timeout=60).text[:800])
print(requests.get(f"{atlas.BASE}/taskrunnerstatus.json", headers=h, timeout=60).text[:500])
print("DONE")
