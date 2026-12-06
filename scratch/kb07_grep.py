import re, sys
f, pat = sys.argv[1], sys.argv[2]
txt = open(f, encoding="utf-8", errors="ignore").read()
with open("scratch/kb07_grep_out.txt", "w", encoding="utf-8") as o:
    for m in re.finditer(pat, txt):
        s = max(0, m.start() - 300); e = min(len(txt), m.end() + 300)
        o.write("..." + txt[s:e].replace("\n", " ") + "...\n\n")
print("DONE")
