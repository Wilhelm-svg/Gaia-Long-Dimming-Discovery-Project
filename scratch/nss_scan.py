"""DR4 NssTwoBodyOrbit (2.6 GB) reduced to the columns every novelty check needs, kept for all rows
(data/dr4_nss_orbits.parquet). Then: do our 18 RV orbit candidates and the compact-companion stars have a
DR4 orbit already?"""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
import gaia_bulk

COLS = ["source_id", "solution_type", "period", "period_error", "eccentricity", "semi_amplitude_primary",
        "semi_amplitude_secondary", "mass_ratio", "significance"]
d = gaia_bulk.scan("NssTwoBodyOrbit", COLS, lambda t: np.ones(len(t), bool), "nss_tbo", workers=16)
d.to_parquet("data/dr4_nss_orbits.parquet", index=False)
print(f"DR4 NSS two-body orbits: {len(d):,} rows, {d.source_id.nunique():,} sources")
print(d.solution_type.value_counts().to_string())
c = pd.read_csv("results/rv_candidates_checked.csv", dtype={"source_id": "int64"})
m = c[["source_id", "simbad_id", "status", "period_d"]].merge(d, on="source_id", how="left")
pd.set_option("display.width", 220)
print("RV orbit candidates with a DR4 NSS solution:", int(m.solution_type.notna().sum()), "of", c.source_id.nunique())
print(m[m.solution_type.notna()].round(3).to_string(index=False))
print("DONE")
