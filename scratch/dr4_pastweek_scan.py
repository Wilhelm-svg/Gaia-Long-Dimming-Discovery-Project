"""Scan every astro-ph paper announced in the past week (arXiv /pastweek listing) for Gaia mentions
in title/abstract, and diff against scratch/dr4_arxiv.json. Complements dr4_update_fetch.py, which
relies on arXiv API phrase search.

Usage: .venv\\Scripts\\python -u scratch\\dr4_pastweek_scan.py
Writes scratch/dr4_pastweek_gaia.json.
"""
import json
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD = ROOT / "scratch" / "dr4_arxiv.json"
OUT = ROOT / "scratch" / "dr4_pastweek_gaia.json"
NS = {"a": "http://www.w3.org/2005/Atom"}
UA = {"User-Agent": "gaia-dimming-research/0.1 (independent research; contact via repo)"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()


def main():
    html = get("https://arxiv.org/list/astro-ph/pastweek?skip=0&show=2000").decode("utf-8", "replace")
    days = re.findall(r"<h3>([^<]+)</h3>", html)
    ids = sorted(set(re.findall(r"arXiv:(\d{4}\.\d{4,5})", html)))
    print("listing days:", days)
    print("ids in past-week listing:", len(ids))
    old_ids = {r["id"] for r in json.loads(OLD.read_text(encoding="utf-8"))}
    hits = []
    for i in range(0, len(ids), 100):
        batch = ids[i:i + 100]
        xml = get("http://export.arxiv.org/api/query?id_list=" + ",".join(batch) + "&max_results=100")
        for e in ET.fromstring(xml).findall("a:entry", NS):
            aid = e.find("a:id", NS).text.rsplit("/abs/", 1)[-1].split("v")[0]
            title = " ".join(e.find("a:title", NS).text.split())
            abst = " ".join(e.find("a:summary", NS).text.split())
            text = title + " " + abst
            if re.search(r"\bGaia\b", text):
                hits.append({
                    "id": aid,
                    "published": e.find("a:published", NS).text[:10],
                    "title": title,
                    "authors": [a.find("a:name", NS).text for a in e.findall("a:author", NS)],
                    "abstract": abst,
                    "dr4": bool(re.search(r"DR4|Data Release 4|fourth (Gaia )?data release", text, re.I)),
                    "in_old": aid in old_ids,
                })
        time.sleep(3.5)
    OUT.write_text(json.dumps(hits, indent=1), encoding="utf-8")
    print(f"Gaia mentions: {len(hits)}; with DR4 wording: {sum(h['dr4'] for h in hits)}; "
          f"not in old file: {sum(not h['in_old'] for h in hits)}")
    for h in sorted(hits, key=lambda x: (x["in_old"], x["id"])):
        flag = "OLD" if h["in_old"] else "NEW"
        print(f"{flag} {'DR4' if h['dr4'] else '   '} {h['id']} {h['published']} "
              f"{h['authors'][0] if h['authors'] else ''} | {h['title'][:100]}")
    OUT.write_text(json.dumps(hits, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
