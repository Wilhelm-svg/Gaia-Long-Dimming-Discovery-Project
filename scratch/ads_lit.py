"""ADS: closest published analogues of Gaia20dhm (multi-year, ~1-mag, grey dimming of a main-sequence
G/K dwarf). Lists bibcode, year, citations and title, so the novelty claim can name its comparisons."""
import sys
sys.path.insert(0, "src")
import requests
from evidence import _env

Q = ['abs:("long-duration" dimming) abs:("main-sequence" OR "main sequence") year:2016-2026',
     'abs:(ASASSN-21qj)', 'abs:(ASASSN-24fw)', 'abs:("Gaia20dhm")',
     'abs:("dimming event" grey OR gray) abs:(star) year:2019-2026 property:refereed',
     'abs:("occultation" "circumplanetary" OR "circumsecondary" disk) abs:("dimming") year:2018-2026']
H = {"Authorization": f"Bearer {_env('ADS_TOKEN')}"}
for q in Q:
    r = requests.get("https://api.adsabs.harvard.edu/v1/search/query", headers=H, timeout=60,
                     params={"q": q, "fl": "bibcode,year,citation_count,title", "rows": 8, "sort": "citation_count desc"})
    print("###", q, r.status_code)
    for d in r.json().get("response", {}).get("docs", []):
        print(f"  {d['bibcode']}  c={d.get('citation_count', 0)}  {d.get('title', [''])[0][:110]}")
print("DONE")
