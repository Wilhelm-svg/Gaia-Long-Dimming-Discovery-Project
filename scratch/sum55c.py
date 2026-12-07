"""#55 exploratory: G_RVS <= 12.5 (the boundary suggested by the controls, chosen after seeing them)."""
import pandas as pd
d = pd.read_csv("results/cc_rvtest.csv", dtype={"source_id": "int64"})
v = pd.read_csv("results/astro_vet.csv", dtype={"source_id": "int64"})[["source_id", "M2_dark", "m1_used", "gmag", "abs_g", "bp_rp"]]
rob = set(pd.read_csv("results/ns_robust.csv", dtype={"source_id": "int64"}).source_id)
d = d.merge(v, on="source_id", how="left")
d["robust2s"] = d.source_id.isin(rob)
b = d[~d.verdict.isin(["NO_RV", "NO_EPOCHS", "TOO_FEW"]) & (d.grvs <= 12.5)]
print(pd.crosstab([b.set, b.solution_type], b.verdict).to_string())
pd.set_option("display.width", 250)
cols = ["source_id", "solution_type", "period", "eccentricity", "grvs", "gmag", "abs_g", "bp_rp", "n_epochs", "K_obs", "K_pred", "K_ratio",
        "chi2_red", "m1_used", "M2_dark", "robust2s", "verdict"]
x = b[(b.set == "candidate") & (b.solution_type == "Orbital") & (b.verdict == "DARK_CONSISTENT")].sort_values("period")
print("\nIndependent (astrometry-only orbit) DARK_CONSISTENT candidates, G_RVS <= 12.5:")
print(x[cols].round(3).to_string(index=False))
x.to_csv("results/cc_dark_confirmed.csv", index=False)
print("DONE")
