"""Print arXiv id, title and first authors for arXiv search result pages."""
import html
import re
import sys
import time
import urllib.parse
import urllib.request

for i, (q, st) in enumerate(a.split("||") for a in sys.argv[1:]):
    if i:
        time.sleep(4)
    url = "https://arxiv.org/search/?" + urllib.parse.urlencode(
        {"query": q, "searchtype": st, "order": "-announced_date_first", "size": 100})
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    h = urllib.request.urlopen(req).read().decode("utf-8", "replace")
    print(f"=== {q} [{st}]")
    for item in h.split('<li class="arxiv-result">')[1:]:
        aid = re.search(r'arxiv.org/abs/([\d.]+)', item)
        title = re.search(r'<p class="title is-5 mathjax">(.*?)</p>', item, re.S)
        auth = re.findall(r'<a href="/search/\?searchtype=author[^>]*>(.*?)</a>', item)
        t = html.unescape(re.sub(r"<.*?>", "", title.group(1))).strip() if title else "?"
        t = " ".join(t.split())
        print(f"{aid.group(1) if aid else '?'} | {t} | {', '.join(auth[:4])}")
