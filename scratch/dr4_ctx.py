"""Print short contexts for given regexes in given full texts.
Usage: python dr4_ctx.py <id> <outname> <regex1> [<regex2> ...]"""
import os, re, sys
D = os.path.dirname(os.path.abspath(__file__))
aid, outname, rxs = sys.argv[1], sys.argv[2], sys.argv[3:]
t = open(os.path.join(D, "dr4_fulltext", aid + ".txt"), encoding="utf-8").read()
t = t.rsplit(" References ", 1)[0]
out = []
for rx in rxs:
    ms = list(re.finditer(rx, t, re.I))
    out.append(f"=== {rx}: {len(ms)} matches")
    last = -10**9
    for m in ms:
        if m.start() - last < 400:
            continue
        last = m.start()
        out.append("- " + t[max(0, m.start() - 250): m.start() + 300])
        if len(out) > 400:
            break
open(os.path.join(D, outname), "w", encoding="utf-8").write("\n".join(out))
print("DONE")
