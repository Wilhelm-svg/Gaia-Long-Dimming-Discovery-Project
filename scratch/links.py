import re
import sys
import urllib.request

url = sys.argv[1]
pat = sys.argv[2] if len(sys.argv) > 2 else ""
h = urllib.request.urlopen(url).read().decode("utf-8", "replace")
print(len(h))
for l in sorted(set(re.findall(r'href="([^"]+)"', h))):
    if pat.lower() in l.lower():
        print(l)
