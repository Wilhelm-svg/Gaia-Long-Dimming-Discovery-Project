"""Run a list of arXiv API queries (one per line in a text file) and write all results to one file.
Usage: python -u scratch/arxiv_batch.py queries.txt out.txt [max] [--abs]"""
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

NS = {"a": "http://www.w3.org/2005/Atom"}
qfile, ofile = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 60
show_abs = "--abs" in sys.argv
with open(ofile, "w", encoding="utf-8") as out:
    for q in [l.strip() for l in open(qfile, encoding="utf-8") if l.strip() and not l.startswith("#")]:
        url = ("http://export.arxiv.org/api/query?search_query=" + urllib.parse.quote(q)
               + f"&sortBy=submittedDate&sortOrder=descending&max_results={n}")
        root = None
        for attempt in range(4):  # back off on HTTP 429 rate limiting
            try:
                root = ET.fromstring(urllib.request.urlopen(url, timeout=90).read())
                break
            except Exception as exc:
                err = exc
                time.sleep(30 * (attempt + 1))
        if root is None:
            out.write(f"# FAIL {q}: {err}\n")
            continue
        entries = root.findall("a:entry", NS)
        out.write(f"\n# {len(entries)} hits: {q}\n")
        for e in entries:
            aid = e.find("a:id", NS).text.rsplit("/abs/", 1)[-1]
            au = [a.find("a:name", NS).text for a in e.findall("a:author", NS)]
            t = " ".join(e.find("a:title", NS).text.split())
            out.write(f"{aid} {e.find('a:published', NS).text[:10]} {au[0] if au else ''}"
                      f"{' +' + str(len(au) - 1) if len(au) > 1 else ''} | {t}\n")
            if show_abs:
                out.write("    " + " ".join(e.find("a:summary", NS).text.split())[:1200] + "\n")
        out.flush()
        time.sleep(6)
print("finished")
