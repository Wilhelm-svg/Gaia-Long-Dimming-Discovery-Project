import json, os, re
D = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(D, "dr4_arxiv.json"), encoding="utf-8"))
with open(os.path.join(D, "dr4_fpr.txt"), "w", encoding="utf-8") as f:
    for p in P:
        if re.search(r"Focused Product|\bFPR\b", p["title"] + p["abstract"]):
            f.write(f"{p['id']} | {p['published']} | {p['authors'][0] if p['authors'] else ''} ({p['n_authors']}) | {p['title']}\n")
print("DONE")
