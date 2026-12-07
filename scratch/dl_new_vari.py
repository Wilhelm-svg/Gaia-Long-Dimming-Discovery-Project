"""Download the small new-in-DR4 variability tables whole (bulk CDN) and save one parquet each in data/.
Prints the columns and row counts so the channels can be designed from the actual schema."""
import sys
sys.path.insert(0, "src")
import numpy as np
import gaia_bulk

for p in sys.argv[1:] or ["VariCompactCompanion", "VariPlanetaryTransit", "VariMicrolensing", "VariFlaringStar"]:
    d = gaia_bulk.scan(p, None, lambda t: np.ones(len(t), bool), p.lower(), workers=32)  # tiny files: latency-bound
    d.to_parquet(f"data/{p}.parquet", index=False)
    print(f"== {p}: {len(d):,} rows, {d.source_id.nunique():,} sources")
    print(list(d.columns))
    print(d.head(2).T.to_string()[:3000], flush=True)
print("DONE")
