"""Are the 3 non-DPAC BH-like candidates (P 84.6, 86.4, 89.4 d) at a scanning-law artefact period?
Compare the period distribution of all quality astrometric orbits and of the high-M2 ones near 80-95 d,
and print sky positions of the three."""
import numpy as np
import pandas as pd
a = pd.read_parquet("data/dr4_nss_astro.parquet")
q = a[(a.significance >= 20) & (a.parallax / a.parallax_error >= 20)]
t = pd.read_csv("results/astro_triage.csv")
bins = np.arange(60, 121, 3)
print("bin  all_quality  triage_rows(M2>m1)")
h1, _ = np.histogram(q.period, bins)
h2, _ = np.histogram(t.period, bins)
for b, x, y in zip(bins, h1, h2):
    print(f"{b:5.0f} {x:8d} {y:6d}")
ids = [5495274698044307584, 5482419311171495808, 2293405887733040640]
pd.set_option("display.width", 200)
print(a[a.source_id.isin(ids)][["source_id", "ra", "dec", "period", "period_error", "eccentricity", "semi_major_axis",
                                 "semi_major_axis_error", "significance", "gof", "parallax"]].to_string(index=False))
print("DONE")
