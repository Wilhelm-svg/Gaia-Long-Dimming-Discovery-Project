"""How many of the current evidence pool (census dr4 + post) are bursting stars by Cody M < -0.25?"""
import pandas as pd

for f in ["alert_census.csv", "alert_census_post.csv"]:
    c = pd.read_csv(f"results/{f}")
    p = c[c.triage.isin(["SINGLE_EVENT", "LONG_STATE", "REPEATER"]) & (c.depth >= 0.8)]
    b = p[p.asym_m < -0.25]
    print(f, "pool", len(p), "bursting", len(b))
    print(pd.crosstab(p.triage, p.asym_m < -0.25).to_string())
    print(b[["Name", "triage", "asym_m", "depth", "Comment"]].head(10).to_string())
print("DONE")
