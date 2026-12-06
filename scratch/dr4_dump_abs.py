import json, os
D = os.path.dirname(os.path.abspath(__file__))
ids = set("""2612.06296 2612.06266 2612.06229 2612.06217 2612.06135 2612.06011 2612.05617 2612.04810 2612.04725 2612.04724
2612.04723 2612.04516 2612.04329 2612.04307 2612.03621 2612.02630 2612.01029 2612.00258 2611.24561 2611.21510 2611.36976
2611.41873 2611.20636 2611.14690 2608.30641 2611.06915 2611.08282 2610.22804 2612.03684 2612.04310""".split())
P = json.load(open(os.path.join(D, "dr4_arxiv.json"), encoding="utf-8"))
with open(os.path.join(D, "dr4_ext_abstracts.txt"), "w", encoding="utf-8") as f:
    for p in P:
        if p["id"] in ids:
            f.write(f"## {p['id']} | {p['title']} | {', '.join(p['authors'][:3])} ({p['n_authors']})\n{p['abstract'][:900]}\n\n")
print("DONE")
