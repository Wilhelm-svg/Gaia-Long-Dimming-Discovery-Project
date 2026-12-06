"""Abstracts of the closest published analogues of Gaia20dhm, for a numbers-based comparison."""
import sys
import textwrap
sys.path.insert(0, "src")
import requests
from evidence import _env

BIBS = ["2023Natur.622..251K", "2023ApJ...954..140M", "2025OJAp....8E.114F", "2026AJ....171...95Z",
        "2026MNRAS.546f2251S"]
H = {"Authorization": f"Bearer {_env('ADS_TOKEN')}"}
r = requests.get("https://api.adsabs.harvard.edu/v1/search/query", headers=H, timeout=60,
                 params={"q": " OR ".join(f"bibcode:{b}" for b in BIBS), "fl": "bibcode,title,abstract", "rows": 10})
for d in r.json()["response"]["docs"]:
    print("###", d["bibcode"], d["title"][0])
    print(textwrap.fill(d.get("abstract", ""), 160))
print("DONE")
