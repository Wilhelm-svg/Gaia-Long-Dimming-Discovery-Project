"""Ad-hoc arXiv API search. Usage: python scratch/arxiv_q.py "<query>" [max] [--abs]
Prints id, date, first author, title (and abstract if --abs)."""
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

NS = {"a": "http://www.w3.org/2005/Atom"}
q = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 50
show_abs = "--abs" in sys.argv
url = ("http://export.arxiv.org/api/query?search_query=" + urllib.parse.quote(q)
       + f"&sortBy=submittedDate&sortOrder=descending&max_results={n}")
root = ET.fromstring(urllib.request.urlopen(url, timeout=60).read())
entries = root.findall("a:entry", NS)
print(f"# {len(entries)} hits: {q}")
for e in entries:
    aid = e.find("a:id", NS).text.rsplit("/abs/", 1)[-1]
    au = [a.find("a:name", NS).text for a in e.findall("a:author", NS)]
    t = " ".join(e.find("a:title", NS).text.split())
    print(f"{aid} {e.find('a:published', NS).text[:10]} {au[0] if au else ''}{' +' + str(len(au)-1) if len(au) > 1 else ''} | {t}")
    if show_abs:
        print("   ", " ".join(e.find("a:summary", NS).text.split())[:900])
