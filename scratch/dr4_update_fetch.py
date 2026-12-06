"""Competition update 2026-12-06: query arXiv API for DR4 papers and diff against scratch/dr4_arxiv.json.

Usage: .venv\\Scripts\\python scratch\\dr4_update_fetch.py
Writes scratch/dr4_update_2026-12-06.json (new records only) and prints a short table.
"""
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD = ROOT / "scratch" / "dr4_arxiv.json"
OUT = ROOT / "scratch" / "dr4_update_2026-12-06.json"
NS = {"a": "http://www.w3.org/2005/Atom"}

QUERIES = [
    'all:"Gaia DR4"',
    'all:"Gaia Data Release 4"',
    'all:"fourth Gaia data release"',
    'all:"Gaia data release 4"',
    'abs:"DR4" AND abs:Gaia',
    'ti:"DR4" AND all:Gaia',
    'abs:Gaia AND abs:"epoch photometry"',
    'abs:Gaia AND abs:"epoch astrometry"',
    'abs:Gaia AND abs:"science alerts"',
    'abs:Gaia AND abs:dimming',
    'abs:Gaia AND abs:fading',
    'abs:Gaia AND abs:dipper',
    'abs:"Gaia alerts"',
]


def fetch(q, n=100):
    url = (
        "http://export.arxiv.org/api/query?search_query="
        + urllib.parse.quote(q)
        + f"&sortBy=submittedDate&sortOrder=descending&max_results={n}"
    )
    with urllib.request.urlopen(url, timeout=60) as r:
        root = ET.fromstring(r.read())
    out = []
    for e in root.findall("a:entry", NS):
        aid = e.find("a:id", NS).text.rsplit("/abs/", 1)[-1]
        aid = aid.split("v")[0] if "v" in aid.split(".")[-1] else aid
        out.append(
            {
                "id": aid,
                "published": e.find("a:published", NS).text[:10],
                "updated": e.find("a:updated", NS).text[:10],
                "title": " ".join(e.find("a:title", NS).text.split()),
                "authors": [a.find("a:name", NS).text for a in e.findall("a:author", NS)],
                "abstract": " ".join(e.find("a:summary", NS).text.split()),
                "cat": e.find("{http://arxiv.org/schemas/atom}primary_category").get("term"),
                "query": q,
            }
        )
    return out


def main():
    old_ids = {r["id"] for r in json.loads(OLD.read_text(encoding="utf-8"))}
    seen = {}
    for q in QUERIES:
        try:
            res = fetch(q)
        except Exception as exc:  # network errors are reported, not hidden
            print(f"FAIL {q}: {exc}")
            continue
        newest = res[0]["published"] if res else "-"
        print(f"{len(res):4d} hits, newest {newest}: {q}")
        for r in res:
            seen.setdefault(r["id"], r)
        time.sleep(3.5)  # arXiv API etiquette
    recent = [r for r in seen.values() if r["published"] >= "2026-12-01"]
    new = [r for r in recent if r["id"] not in old_ids]
    print(f"\nrecords with published >= 2026-12-01: {len(recent)}; not in old file: {len(new)}")
    for r in sorted(new, key=lambda x: x["published"], reverse=True):
        print(f"{r['id']} {r['published']} {r['authors'][0] if r['authors'] else ''} | {r['title'][:110]}")
    OUT.write_text(json.dumps(new, indent=1), encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
