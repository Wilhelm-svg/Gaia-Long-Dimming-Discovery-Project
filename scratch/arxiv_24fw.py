"""Find the arXiv version of Forés-Toribio+2025 (ASASSN-24fw occultation survey of 46 systems), download
its source/HTML, and grep the event table for Gaia20dhm's position (RA 256.2049, Dec -53.3885 =
17:04:49.2 -53:23:19) and for our other leads."""
import re
import sys
sys.path.insert(0, "src")
import requests
from evidence import _env

H = {"Authorization": f"Bearer {_env('ADS_TOKEN')}"}
r = requests.get("https://api.adsabs.harvard.edu/v1/search/query", headers=H, timeout=60,
                 params={"q": "bibcode:2025OJAp....8E.114F", "fl": "identifier,bibcode"})
ids = r.json()["response"]["docs"][0]["identifier"]
arx = [i.split(":")[-1] for i in ids if i.lower().startswith("arxiv:")]
print("identifiers", ids, "arXiv", arx, flush=True)
aid = arx[0]
for url in [f"https://arxiv.org/html/{aid}", f"https://arxiv.org/abs/{aid}"]:
    t = requests.get(url, timeout=120).text
    print(url, len(t), flush=True)
    if len(t) > 50000:
        break
open(f"data/cache/arxiv_{aid}.html", "w", encoding="utf-8").write(t)
txt = re.sub(r"<[^>]+>", " ", t)
for pat in ["17:04:49", "17 04 49", "170449", "256.20", "Gaia20dhm", "Gaia23btd", "Gaia20emj", "Gaia19dpn", "Gaia19bis",
            "Gaia17akq", "05:", "Table"]:
    hits = [m.start() for m in re.finditer(re.escape(pat), txt)]
    print(pat, len(hits), [re.sub(r"\s+", " ", txt[max(0, h - 80):h + 120]) for h in hits[:2]] if pat not in ("05:", "Table") else "")
# list every J-name / coordinate-like token in the occultation table section
coords = sorted(set(re.findall(r"\b\d{2}:\d{2}:\d{2}(?:\.\d+)?\s*[+-−]\d{2}:\d{2}:\d{2}", txt)))
print("coordinate strings found:", len(coords), coords[:80])
names = sorted(set(re.findall(r"\b(?:ASASSN-\d\d[a-z]+|Gaia\d\d[a-z]+|ZTF\d\d[a-z]+|TYC [\d-]+|EPIC \d+|V\d{3,4} [A-Z][a-z]{2})\b", txt)))
print("object names:", names)
print("DONE")
