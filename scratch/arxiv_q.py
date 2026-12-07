"""arXiv search: python scratch/arxiv_q.py "query1" "query2" ... (arXiv API syntax). Prints date, id, title."""
import re
import sys
import time
import requests

# PowerShell mangles embedded double quotes in arguments, so queries can also come from a file (one per line)
qs = open(sys.argv[2]).read().splitlines() if sys.argv[1:2] == ["--file"] else sys.argv[1:]
for q in [x for x in qs if x.strip()]:
    r = requests.get("https://export.arxiv.org/api/query", params={"search_query": q, "sortBy": "submittedDate",
                     "sortOrder": "descending", "max_results": 15}, timeout=90)
    print(f"== {q}")
    for e in re.findall(r"<entry>(.*?)</entry>", r.text, re.S):
        t = " ".join(re.search(r"<title>(.*?)</title>", e, re.S).group(1).split())
        print(" ", re.search(r"<published>(.{10})", e).group(1), re.search(r"<id>http://arxiv.org/abs/(.*?)</id>", e).group(1), t[:150])
    time.sleep(3)
print("DONE")
