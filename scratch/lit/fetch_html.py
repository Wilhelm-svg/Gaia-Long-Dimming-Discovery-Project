"""Fetch an arXiv HTML paper, keep LaTeX alttext for math, write wrapped plain text.
Usage: python scratch/lit/fetch_html.py <arxiv_id_with_version> <outname>
"""
import html as H
import re
import sys
import textwrap
import urllib.request as u

aid, name = sys.argv[1], sys.argv[2]
url = f"https://arxiv.org/html/{aid}"
req = u.Request(url, headers={"User-Agent": "Mozilla/5.0"})
h = u.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
h = re.sub(r"<(script|style)[\s\S]*?</\1>", " ", h)
# replace each <math ... alttext="X"> ... </math> by $X$
h = re.sub(r'<math[^>]*alttext="([^"]*)"[\s\S]*?</math>', lambda m: " $" + m.group(1) + "$ ", h)
t = re.sub(r"<[^>]+>", " ", h)
t = H.unescape(t)
t = re.sub(r"\s+", " ", t)
open(f"scratch/lit/{name}.txt", "w", encoding="utf-8").write("\n".join(textwrap.wrap(t, 200)))
print(name, len(t))
