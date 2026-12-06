"""Novelty check beyond the alert name: ADS full-text search for every catalogue designation of a
lead (Gaia DR2/DR3/DR4 source_id, AllWISE, 2MASS-style and ASAS-SN V3 names, truncated J-names)."""
import sys
sys.path.insert(0, "src")
import requests
from evidence import _env

LEADS = {
    "Gaia20dhm": ["5923890272191591680", "J170449.20-532318.8", "J170449.19-532318.7", "AV3_170449.19-532318.7",
                  "J1704-5323", "J170449", "Gaia20dhm", "AT2020kbb", "AT 2020"],
    "Gaia23btd": ["5931782154434729600", "Gaia23btd"],
    "Gaia20emj": ["139780157325418240", "Gaia20emj"],
    "Gaia19dpn": ["6099341507268272384", "Gaia19dpn"],
}
H = {"Authorization": f"Bearer {_env('ADS_TOKEN')}"}
for lead, names in LEADS.items():
    for n in names:
        if n.startswith("AT 20"):
            continue
        r = requests.get("https://api.adsabs.harvard.edu/v1/search/query", headers=H, timeout=60,
                         params={"q": f'full:"{n}"', "fl": "bibcode,title", "rows": 10})
        docs = r.json().get("response", {}).get("docs", [])
        print(lead, repr(n), r.status_code, len(docs), [d["bibcode"] for d in docs][:6], flush=True)
print("DONE")
