"""DR3 compact-companion lists for the NS-candidate novelty check (#54c):
VizieR whole tables (ASU-TSV, IDIA/CfA mirrors) for Shahaf+2023 (J/MNRAS/518/2991) and Shahaf+2024
(J/MNRAS/529/3729), plus Gaia source_ids printed in the arXiv HTML of El-Badry+2024 (NS in wide orbits,
2402.06722), Shahaf+2024 (2309.15143), Shahaf+2023 (2209.00828). Output: results/dr3_cc_ids.csv."""
import re
import time
import requests
import pandas as pd

ids = {}
for src in ["J/MNRAS/518/2991", "J/MNRAS/529/3729"]:
    for m in ["https://vizier.idia.ac.za", "https://vizier.cfa.harvard.edu"]:
        try:
            r = requests.get(f"{m}/viz-bin/asu-tsv", params={"-source": src, "-out.max": "unlimited", "-out": "**"},
                             timeout=300)
            errs = [l for l in r.text.splitlines() if l.startswith("#***")]
            found = set(re.findall(r"(?<!\d)(\d{17,19})(?!\d)", r.text))
            print(f"{src} via {m}: HTTP {r.status_code}, {len(r.text) // 1000} kB, {len(found)} ids, errors {errs[:2]}", flush=True)
            if r.status_code == 200 and found:
                for s in found:
                    ids.setdefault(int(s), set()).add(src)
                break
        except Exception as e:
            print(src, m, "ERROR", str(e)[:100], flush=True)
for p in ["2402.06722", "2309.15143", "2209.00828", "2405.00089"]:
    try:
        r = requests.get(f"https://arxiv.org/html/{p}", timeout=120)
        found = set(re.findall(r"(?<!\d)(\d{17,19})(?!\d)", r.text)) if r.status_code == 200 else set()
        print(f"arXiv {p}: HTTP {r.status_code}, {len(r.text) // 1000} kB, {len(found)} ids", flush=True)
        for s in found:
            ids.setdefault(int(s), set()).add(p)
    except Exception as e:
        print(p, "ERROR", str(e)[:100])
    time.sleep(3)
d = pd.DataFrame([(k, ",".join(sorted(v))) for k, v in ids.items()], columns=["source_id", "refs"])
d.to_csv("results/dr3_cc_ids.csv", index=False)
c = pd.read_csv("results/astro_vet.csv", dtype={"source_id": "int64"})
c = c[c.cls == "NS_CANDIDATE"].merge(d, on="source_id", how="left")
print(f"{len(d)} ids; NS candidates matched: {c.refs.notna().sum()} of {len(c)}")
print(c[c.refs.notna()][["source_id", "M2_dark", "period", "refs", "simbad_id"]].to_string(index=False))
print("DONE")
