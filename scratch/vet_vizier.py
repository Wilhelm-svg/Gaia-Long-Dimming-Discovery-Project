"""Scan all VizieR catalogues (Harvard mirror) within 3" of each lead; save raw TSV and print catalogue list."""
import requests
from urllib.parse import quote

leads = [(423817344029845632, 13.368083, 56.672482), (190305847655407872, 83.091152, 37.684257),
         (589144993319723520, 141.123888, 9.171586), (984455913547030656, 115.622944, 53.398762),
         (5876039904137191040, 231.665457, -59.491930)]

for s, ra, dec in leads:
    c = quote(f"{ra}{dec:+}")
    u = f"https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-c={c}&-c.rs=3&-out.max=3&-out.add=_r"
    print("=====", s, u, flush=True)
    try:
        r = requests.get(u, timeout=300)
        txt = r.text
        open(f"scratch/vizier_{s}.tsv", "w", encoding="utf-8").write(txt)
        lines = txt.splitlines()
        for i, ln in enumerate(lines):
            if ln.startswith("#Name: ") or ln.startswith("#Title: "):
                print("  ", ln, flush=True)
        print("  status", r.status_code, "bytes", len(txt), flush=True)
    except Exception as e:
        print("  ERROR", repr(e)[:200], flush=True)
print("EXIT", flush=True)
