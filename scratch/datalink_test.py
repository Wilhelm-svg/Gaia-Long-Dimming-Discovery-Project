"""Validate src/datalink.py on Gaia BH1/BH2/BH3: one batched request per product; shapes, columns, a sample row."""
import sys
import time

sys.path.insert(0, "src")
import datalink  # noqa: E402

IDS = [4373465352415301632, 5870569352746779008, 4318465066420528000]  # BH1, BH2, BH3
for prod in ["EPOCH_PHOTOMETRY", "EPOCH_PARAMETERS_RVS_SINGLE", "EPOCH_ASTROMETRY"]:
    t0 = time.time()
    try:
        d = datalink.fetch(IDS, prod)
    except datalink.DataLinkError as e:
        print(prod, "FAILED:", e, flush=True)
        continue
    print(f"== {prod}: {time.time() - t0:.1f} s", flush=True)
    for s, x in d.items():
        print(f"  {s}: {x.shape}", flush=True)
    x = next((v for v in d.values() if len(v)), None)
    if x is not None:
        print("  columns:", list(x.columns), flush=True)
        r = x.iloc[0]
        for c in x.columns[:40]:
            print(f"    {c} = {str(r[c])[:100]}", flush=True)
print("DONE")
