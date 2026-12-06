"""Fetch DR4-related arXiv papers via the arXiv API (Atom) and save as JSON.
Usage: python scratch/dr4_landscape_fetch.py
Keeps >= 3.5 s between requests (arXiv API etiquette).
"""
import json, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
QUERIES = [
    'all:"Gaia DR4"',
    'all:"Gaia Data Release 4"',
    'abs:"DR4" AND abs:Gaia AND submittedDate:[202609010000 TO 202612312359]',
    'all:"Gaia Focused Product Release"',
    'all:"Gaia FPR"',
    'ti:Gaia AND submittedDate:[202611200000 TO 202612312359]',
    'abs:Gaia AND submittedDate:[202612010000 TO 202612312359]',
    'au:"Gaia Collaboration" AND submittedDate:[202606010000 TO 202612312359]',
]
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dr4_arxiv.json")


def fetch(q, start, n=200):
    url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": q, "start": start, "max_results": n,
         "sortBy": "submittedDate", "sortOrder": "descending"})
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read()


def parse(xml):
    root = ET.fromstring(xml)
    out = []
    for e in root.findall("a:entry", NS):
        aid = e.find("a:id", NS).text.rsplit("/abs/", 1)[-1]
        authors = [a.find("a:name", NS).text for a in e.findall("a:author", NS)]
        out.append({
            "id": aid.split("v")[0] if aid[:4].isdigit() else aid,
            "published": e.find("a:published", NS).text[:10],
            "title": " ".join(e.find("a:title", NS).text.split()),
            "authors": authors[:4], "n_authors": len(authors),
            "abstract": " ".join(e.find("a:summary", NS).text.split()),
            "cat": e.find("arxiv:primary_category", NS).attrib.get("term"),
        })
    return out


papers = {}
for q in QUERIES:
    for start in (0, 200):
        try:
            got = parse(fetch(q, start))
        except Exception as ex:  # network hiccup: record and move on
            print("ERR", q, start, ex)
            got = []
        for p in got:
            papers.setdefault(p["id"], p)
        print(f"{q!r} start={start}: {len(got)} (total {len(papers)})", flush=True)
        time.sleep(3.5)
        if len(got) < 200:
            break

json.dump(sorted(papers.values(), key=lambda p: p["published"], reverse=True),
          open(OUT, "w", encoding="utf-8"), indent=1)
print("saved", len(papers), "DONE")
