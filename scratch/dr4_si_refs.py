"""List DR4 Special-Issue references cited by the overview paper (2612.06191) and flag
which titles we did NOT find on arXiv. Output: scratch/dr4_si_refs.txt"""
import json, os, re
D = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(D, "dr4_fulltext", "2612.06191.txt"), encoding="utf-8").read()
refs = t.rsplit(" References ", 1)[-1]
# reference entries look like: "Author et al. (2026) A. B, C. D Gaia Data Release 4: Title. A&A, in press (Gaia DR4 SI)."
items = re.findall(r"(Gaia (?:Data Release 4|DR4)[\s.:]+[^.]{5,200}\.)\s*(?:A&A|arXiv|in prep|Astron)", refs)
papers = json.load(open(os.path.join(D, "dr4_arxiv.json"), encoding="utf-8"))
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
titles = {norm(p["title"]): p["id"] for p in papers}
out = []
for it in sorted(set(items)):
    key = norm(it)[:60]
    hit = next((aid for nt, aid in titles.items() if key[18:55] and key[18:55] in nt), None)
    out.append(f"{hit or 'NOT_ON_ARXIV_FOUND'} | {it}")
open(os.path.join(D, "dr4_si_refs.txt"), "w", encoding="utf-8").write("\n".join(out))
print(len(out), sum('NOT_ON' in o for o in out), "DONE")
