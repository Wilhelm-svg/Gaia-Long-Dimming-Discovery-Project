"""Print short context windows around a regex in cached full texts.
Usage: python scratch/ctx_grep.py <arxiv_id> <regex> [width] [maxhits]"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
aid, pat = sys.argv[1], sys.argv[2]
w = int(sys.argv[3]) if len(sys.argv) > 3 else 250
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 15
f = ROOT / "scratch" / "fulltext_update" / f"{aid}.txt"
if not f.exists():
    f = next((ROOT / "scratch" / "dr4_fulltext").glob(f"{aid}*"), None)
txt = re.sub(r"\s+", " ", f.read_text(encoding="utf-8", errors="replace"))
for i, m in enumerate(re.finditer(pat, txt, re.I)):
    if i >= mx:
        break
    print(f"[{i}] ...{txt[max(0, m.start() - w):m.end() + w]}...\n")
