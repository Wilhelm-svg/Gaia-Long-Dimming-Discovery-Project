import re, requests
t = requests.get("https://www.cosmos.esa.int/web/gaia/dr4-known-issues", timeout=60).text
for m in re.finditer(r'href="([^"]+)"', t):
    h = m.group(1)
    if re.search(r"document|download|\.csv|\.gz|\.fits|\.zip|\.ecsv|\.parquet", h, re.I):
        # show nearby text to identify which issue it belongs to
        ctx = re.sub(r"<[^>]+>", " ", t[max(0, m.start() - 300):m.start()])
        print(h, "||", " ".join(ctx.split())[-120:])
print("DONE")
