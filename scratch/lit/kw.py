"""Print lines (with line numbers) of a wrapped text file that match any keyword (case-insensitive).
Usage: python scratch/lit/kw.py <name> kw1 kw2 ...   -> writes scratch/lit/<name>_kw.txt
"""
import sys

name, kws = sys.argv[1], [k.lower() for k in sys.argv[2:]]
lines = open(f"scratch/lit/{name}.txt", encoding="utf-8").read().splitlines()
out = [f"{i}: {l}" for i, l in enumerate(lines) if any(k in l.lower() for k in kws)]
open(f"scratch/lit/{name}_kw.txt", "w", encoding="utf-8").write("\n".join(out))
print(len(out))
