"""Extract PDF text and print lines (with context) matching a regex."""
import re
import sys

import pypdf

pdf, pat = sys.argv[1], sys.argv[2]
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
lines = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(pdf).pages).splitlines()
rx = re.compile(pat, re.I)
shown = set()
for i, l in enumerate(lines):
    if rx.search(l):
        for j in range(max(0, i - ctx), min(len(lines), i + ctx + 1)):
            if j not in shown:
                print(f"{j}: {lines[j]}")
                shown.add(j)
        print("--")
