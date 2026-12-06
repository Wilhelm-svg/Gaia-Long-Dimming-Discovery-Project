"""Tiny grep that writes to logs/grep.out (the interactive console wedges on long output).
Usage: python tools/grep.py PATTERN file [file ...]"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
pat = re.compile(sys.argv[1])
with open(ROOT / "logs" / "grep.out", "w", encoding="utf-8") as out:
    for f in sys.argv[2:]:
        for i, line in enumerate(open(ROOT / f, encoding="utf-8", errors="replace"), 1):
            if pat.search(line):
                out.write(f"{f}:{i}: {line.rstrip()[:300]}\n")
    out.write("DONE\n")
