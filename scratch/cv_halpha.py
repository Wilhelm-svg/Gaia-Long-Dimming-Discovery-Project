"""H-alpha (DR4 ESP-ELS pseudo-EW; negative = emission) for census faders in the CV corner vs the rest.
Nova-likes show Balmer emission (kb/07). Positive control: the two alert-class CVs (Gaia19cyj = HV And, Gaia19cas)."""
import sys
import pandas as pd
sys.path.insert(0, "src")
from tap import query

c = pd.read_csv("results/alert_census.csv", dtype={"source_id": "int64"})
ids = ",".join(str(s) for s in c.source_id)
h = query(f"SELECT source_id, ew_espels_halpha AS ew, ew_espels_halpha_uncertainty AS ew_err, "
          f"spectraltype_espels AS els_type, flags_espels_halpha AS ha_flag FROM gaiadr4.ap_xp WHERE source_id IN ({ids})",
          name="census_halpha_277")
d = c.merge(h, on="source_id", how="left")
d["emission"] = (d.ew < -3 * d.ew_err) & (d.ew < -5)  # >3 sigma and stronger than 5 A
print("H-alpha measured:", int(d.ew.notna().sum()), "of", len(d))
print(pd.crosstab(d.blue_subMS, d.emission, margins=True).to_string())
cols = ["Name", "Class", "best_class", "triage", "bp_rp0", "abs_g", "depth", "ew", "ew_err", "els_type", "Comment"]
pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 50)
print("\nCV corner with H-alpha emission:")
print(d[d.blue_subMS & d.emission].sort_values("ew")[cols].to_string(index=False))
print("\nPositive controls:")
print(d[d.Name.isin(["Gaia19cyj", "Gaia19cas", "Gaia19apf", "Gaia19dss"])][cols].to_string(index=False))
d.to_csv("results/alert_census_halpha.csv", index=False)
print("DONE")
