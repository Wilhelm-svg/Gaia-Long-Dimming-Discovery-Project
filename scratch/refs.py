import glob, re
mods = ["score", "score2", "review", "verify", "vet_one", "ztf", "assemble", "fetch_latent", "dip_search", "eb_rv", "competition"]
files = glob.glob("src/*.py") + glob.glob("*.ps1")
for m in mods:
    hits = []
    for f in files:
        if f.replace("\\", "/").endswith(f"/{m}.py"):
            continue
        t = open(f, encoding="utf-8", errors="ignore").read()
        if re.search(rf"(import {m}\b|from {m} import|\b{m}\.py)", t):
            hits.append(f)
    print(m, "->", hits)
print("DONE")
