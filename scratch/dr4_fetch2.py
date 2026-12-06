"""Second pass: targeted title/abstract queries to catch DPAC DR4 papers missed by phrase search.
Merges into scratch/dr4_arxiv.json. >= 3.5 s between requests."""
import json, os, time, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dr4_landscape_fetch_lib import fetch, parse  # noqa

D = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(D, "dr4_arxiv.json")
papers = {p["id"]: p for p in json.load(open(P, encoding="utf-8"))}
W = "submittedDate:[202611010000 TO 202612312359]"
QUERIES = [
    f'ti:"Data Release 4" AND {W}',
    f'ti:"DR4" AND {W}',
    f'ti:Gaia AND {W}',
    f'abs:"Gaia DR4" AND {W}',
    f'abs:"Data Release 4" AND {W}',
    f'abs:"fourth Gaia data release" AND {W}',
    f'abs:"Gaia" AND abs:"epoch" AND {W}',
    f'au:Holl AND abs:Gaia AND {W}',
    f'au:Eyer AND abs:Gaia AND {W}',
    f'au:Rimoldini AND {W}',
    f'au:Hodgkin AND {W}',
    f'au:Bailer_Jones AND {W}',
    f'au:Riello AND {W}',
    f'au:Pourbaix AND {W}',
    f'au:Lindegren AND {W}',
    f'au:Fouesneau AND {W}',
    f'au:Ulla AND {W}',
    f'au:Siopis AND {W}',
    f'au:Mowlavi AND {W}',
    f'au:Panuzzo AND {W}',
]
log = open(os.path.join(D, "dr4_fetch2.log"), "w", encoding="utf-8")
for q in QUERIES:
    try:
        got = parse(fetch(q, 0, 300))
    except Exception as ex:
        got = []
        log.write(f"ERR {q} {ex}\n")
    new = [p for p in got if p["id"] not in papers]
    for p in got:
        papers.setdefault(p["id"], p)
    log.write(f"{q}: {len(got)} got, {len(new)} new\n")
    for p in new:
        log.write(f"   NEW {p['id']} {p['title'][:100]}\n")
    log.flush()
    time.sleep(3.5)
json.dump(sorted(papers.values(), key=lambda p: p["published"], reverse=True),
          open(P, "w", encoding="utf-8"), indent=1)
log.write(f"saved {len(papers)} DONE\n")
log.close()
print("DONE")
