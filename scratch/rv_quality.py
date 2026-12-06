"""Design data for #44c (RV artefact check). Compares the shape statistics of the RV-anomaly rows (no NSS
solution) with real orbits: Gaia BH1/BH2 and stars with a DR4 SB1 orbit passing the same RV cuts.
A real orbit gives amp / sd ~ 2.8 (circular) to ~5 (eccentric) and moderate skew; one bad transit gives a large
amp / sd and |skew| ~ 5. Prints distributions only."""
import glob
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from tap import query, CACHE
from rv_anomalies import SELECT, RV_CUTS, SPAN2

c = pd.read_parquet(CACHE / "rv44_controls_all.parquet")
c["ratio"] = c.rv_amp / c.rv_sd
print("controls:\n", c[["source_id", "rv_amp", "rv_sd", "ratio", "rv_skewness", "rv_abbe", "n_rv", "rv_err"]].round(2).to_string())

a = pd.concat([pd.read_parquet(f) for f in glob.glob(str(CACHE / "rv44_hpx2_*.parquet"))], ignore_index=True)
a["ratio"] = a.rv_amp / a.rv_sd
print(f"\nanomaly rows (no NSS), {len(a)} from {len(glob.glob(str(CACHE / 'rv44_hpx2_*.parquet')))} chunks")
print(a[["rv_amp", "rv_sd", "ratio", "rv_skewness", "rv_abbe", "n_rv"]].describe(percentiles=[.05, .25, .5, .75, .95, .99]).round(2).to_string())

w = f"r.source_id BETWEEN 0 AND {8 * SPAN2 - 1} AND " + RV_CUTS + " AND f.non_single_star > 0"
sel = SELECT.replace("FROM gaiadr4.all_source_rvs AS r", ", o.nss_solution_type, o.period, o.eccentricity FROM gaiadr4.all_source_rvs AS r") \
    .replace("WHERE {where}", "JOIN gaiadr4.nss_two_body_orbit AS o ON o.source_id = r.source_id WHERE {where}")
s = query(sel.format(where=w + " AND o.nss_solution_type LIKE 'SB1%'"), name="rv44c_sb1_ref", mode="sync", timeout=600)
s["ratio"] = s.rv_amp / s.rv_sd
print(f"\nreference: DR4 SB1 orbits passing the same RV cuts (chunks 0-7): {len(s)}")
print(s[["rv_amp", "rv_sd", "ratio", "rv_skewness", "rv_abbe", "n_rv", "eccentricity", "period"]].describe(percentiles=[.05, .25, .5, .75, .95, .99]).round(2).to_string())
for lab, x in [("anomaly", a), ("SB1 ref", s)]:
    print(f"{lab}: |skew| > 3: {(x.rv_skewness.abs() > 3).mean():.3f}; ratio > 6: {(x.ratio > 6).mean():.3f}")
print("DONE")
