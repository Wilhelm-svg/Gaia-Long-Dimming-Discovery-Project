"""Append one row to docs/trial_log.md from a text file (avoids PowerShell quoting and echo noise).
Usage: python scratch/tl_add.py scratch/row.txt"""
import sys

row = open(sys.argv[1], encoding="utf-8").read().strip()
with open("docs/trial_log.md", "a", encoding="utf-8") as f:
    f.write("\n" + row + "\n")
print("appended", row[:60])
print("DONE")
