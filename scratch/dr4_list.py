import json, os, collections, sys
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dr4_arxiv.json")
papers = json.load(open(P, encoding="utf-8"))
months = collections.Counter(p["published"][:7] for p in papers)
print(sorted(months.items()))
since = sys.argv[1] if len(sys.argv) > 1 else "2026-06"
out = os.path.join(os.path.dirname(P), "dr4_list.txt")
with open(out, "w", encoding="utf-8") as f:
    for p in papers:
        if p["published"] >= since:
            f.write(f'{p["id"]} | {p["published"]} | {p["n_authors"]} au | {", ".join(p["authors"][:3])} | {p["title"]}\n')
print("wrote", out, "DONE")
