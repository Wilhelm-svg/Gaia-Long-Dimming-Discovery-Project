"""Append a row (read from a text file) to docs/trial_log.md. Usage: python scratch/add_row.py rowfile.txt"""
import sys
from pathlib import Path

row = Path(sys.argv[1]).read_text(encoding="utf-8").strip()
p = Path("docs/trial_log.md")
p.write_text(p.read_text(encoding="utf-8").rstrip("\n") + "\n" + row + "\n", encoding="utf-8")
print("DONE")
