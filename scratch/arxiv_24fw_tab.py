"""Extract the occultation-survey table of Forés-Toribio+2025 (46 systems) from the cached arXiv HTML:
print each HTML table's header and first rows, and every 17-19 digit Gaia id in the paper."""
import re

h = open("data/cache/arxiv_2507.03080.html", encoding="utf-8").read()
ids = sorted(set(re.findall(r"\b\d{17,19}\b", re.sub(r"<[^>]+>", " ", h))))
print("Gaia-like ids:", len(ids), ids[:60])
for k, tab in enumerate(re.findall(r"<table.*?</table>", h, flags=re.S)):
    rows = re.findall(r"<tr.*?</tr>", tab, flags=re.S)
    cells = [[re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c)).strip() for c in re.findall(r"<t[dh].*?</t[dh]>", r, flags=re.S)]
             for r in rows]
    print(f"--- table {k}: {len(rows)} rows")
    for c in cells[:3] + (cells[-2:] if len(cells) > 5 else []):
        print("   ", " | ".join(c)[:220])
    if len(rows) > 30:
        print("   names:", [c[0] for c in cells if c][:70])
for t in ["5923890272191591680", "5931782154434729600", "139780157325418240", "6099341507268272384"]:
    print(t, t in h)
print("DONE")
