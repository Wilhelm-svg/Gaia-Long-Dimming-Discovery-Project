"""ADS API check: token works, and a full-text search finds a known paper (positive control), then the leads."""
import requests
from pathlib import Path

tok = [l.split("=", 1)[1].strip() for l in Path(".env").read_text().splitlines() if l.startswith("ADS_TOKEN=")][0]
H = {"Authorization": f"Bearer {tok}"}
for base in ("https://api.adsabs.harvard.edu/v1", "https://scixplorer.org/v1"):
    try:
        r = requests.get(f"{base}/search/query", headers=H, timeout=60,
                         params={"q": 'full:"Gaia19aow"', "fl": "bibcode,title", "rows": 5})
        print(base, r.status_code, r.text[:400])
        if r.status_code == 200:
            for name in ("Gaia19dpn", "Gaia20emj", "Gaia19bis", "Gaia17akq", "Gaia20eil"):
                q = requests.get(f"{base}/search/query", headers=H, timeout=60,
                                 params={"q": f'full:"{name}"', "fl": "bibcode,title", "rows": 5}).json()
                print(name, q["response"]["numFound"], [d["bibcode"] for d in q["response"]["docs"]])
            break
    except Exception as e:
        print(base, "FAIL", str(e)[:150])
print("DONE")
