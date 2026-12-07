"""Remove the duplicated #61 row (appended twice) and fill in its result."""
lines = open("docs/trial_log.md", encoding="utf-8").read().split("\n")
idx = [i for i, l in enumerate(lines) if l.startswith("| 61 |")]
assert len(idx) == 2 and lines[idx[0]] == lines[idx[1]], idx
del lines[idx[1]]
if idx[1] < len(lines) and lines[idx[1]] == "" and lines[idx[1] - 1] == "":
    del lines[idx[1]]
res = open("scratch/row61_result.txt", encoding="utf-8").read().strip()
i = idx[0]
assert lines[i].endswith("| (pending) |")
lines[i] = lines[i][: -len("(pending) |")] + res + " |"
open("docs/trial_log.md", "w", encoding="utf-8").write("\n".join(lines))
print("fixed row", i + 1)
print("DONE")
