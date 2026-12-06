"""Download the Gaia Science Alerts index (alerts.csv) and print the rows for our six target alerts,
plus population counts of alerts whose comment/class suggests fading. Usage: python scratch/gsa_six.py"""
import csv
import io
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "scratch" / "gsa_alerts.csv"
TARGETS = ["Gaia17akq", "Gaia19apf", "Gaia19dss", "Gaia19cvt", "Gaia18dhi", "Gaia19axx"]

if not CSV.exists():
    CSV.write_bytes(urllib.request.urlopen("https://gsaweb.ast.cam.ac.uk/alerts/alerts.csv", timeout=180).read())
rows = list(csv.DictReader(io.StringIO(CSV.read_text(encoding="utf-8", errors="replace"))))
print("columns:", list(rows[0].keys()))
print("n alerts:", len(rows))
key = list(rows[0].keys())[0]
for r in rows:
    if r[key].strip() in TARGETS:
        print({k.strip(): v for k, v in r.items()})
comm = [k for k in rows[0] if "comment" in k.lower()][0]
cls = [k for k in rows[0] if "class" in k.lower()][0]
fade = [r for r in rows if any(w in r[comm].lower() for w in ("fade", "fading", "dimm", "dip"))]
print("alerts with fade/dim/dip in comment:", len(fade))
print("their published classes:", Counter(r[cls].strip() for r in fade).most_common(15))
