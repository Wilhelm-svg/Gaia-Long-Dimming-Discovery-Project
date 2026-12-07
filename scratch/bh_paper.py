"""How does 2612.04307 (26 DR4 BH candidates) name its objects? Print text around 'Table' and any 'Gaia' names."""
import re
import requests
h = requests.get("https://arxiv.org/html/2612.04307", timeout=120).text
t = re.sub(r"<[^>]+>", " ", h)
t = re.sub(r"\s+", " ", t)
for m in sorted(set(re.findall(r"Gaia[ -]?(?:DR4|BH|DR3)[ -]?[\w+\-.]{1,25}", t)))[:80]:
    print(m)
i = t.find("Table 1")
print(t[i:i + 3000])
for k in [m.start() for m in re.finditer("candidate", t)][:5]:
    print("...", t[max(0, k - 300):k + 300])
print("DONE")
