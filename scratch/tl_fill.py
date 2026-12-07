"""Fill the '(pending)' result cell of one trial row. Usage: python scratch/tl_fill.py 62 scratch/row62_result.txt"""
import sys

num, path = sys.argv[1], sys.argv[2]
lines = open("docs/trial_log.md", encoding="utf-8").read().split("\n")
idx = [i for i, l in enumerate(lines) if l.startswith(f"| {num} |")]
assert len(idx) == 1, idx
i = idx[0]
assert lines[i].endswith("| (pending) |"), lines[i][-40:]
lines[i] = lines[i][: -len("(pending) |")] + open(path, encoding="utf-8").read().strip() + " |"
open("docs/trial_log.md", "w", encoding="utf-8").write("\n".join(lines))
print("filled", num)
print("DONE")
