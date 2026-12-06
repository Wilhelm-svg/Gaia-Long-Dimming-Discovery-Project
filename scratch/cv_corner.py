"""How many census REPEATER/LONG_STATE alerts sit in the CV corner (dereddened BP-RP < 0.7, M_G > 3)?
Nova-like low states (VY Scl) are the expected class there (kb/07; Abril+2020 NL centroid M_G 5.6, BP-RP 0.37)."""
import pandas as pd

c = pd.read_csv("results/alert_census.csv", dtype={"source_id": "int64"})
print("rows", len(c), "with abs_g", int(c.abs_g.notna().sum()))
print(pd.crosstab(c.triage, c.blue_subMS).to_string())
cv = c[c.blue_subMS & c.triage.isin(["REPEATER", "LONG_STATE", "SINGLE_EVENT"])]
cols = ["Name", "Class", "best_class", "triage", "gmag", "bp_rp0", "abs_g", "depth", "n_episodes", "faint_span_d", "dec", "b", "Comment"]
pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 55)
print(cv.sort_values("abs_g")[cols].to_string(index=False))
cv[["Name", "source_id", "ra", "dec"]].to_csv("results/cv_corner_candidates.csv", index=False)
print("DONE")
