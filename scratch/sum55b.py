"""#55 v2: same verdicts restricted to G_RVS <= 12 (the #44c rule from Lobel+2026: DR4 epoch RVs fainter than
G_RVS 12 carry template-mismatch artefacts). Independence: AstroSpectroSB1 orbits already used Gaia RVs, so only
'Orbital' (astrometry-only) solutions give an independent RV test."""
import pandas as pd
d = pd.read_csv("results/cc_rvtest.csv", dtype={"source_id": "int64"})
v = pd.read_csv("results/astro_vet.csv", dtype={"source_id": "int64"})[["source_id", "M2_dark", "m1_used", "gmag", "abs_g", "bp_rp", "parallax"]]
rob = set(pd.read_csv("results/ns_robust.csv", dtype={"source_id": "int64"}).source_id)
d = d.merge(v, on="source_id", how="left")
d["robust2s"] = d.source_id.isin(rob)
tested = ~d.verdict.isin(["NO_RV", "NO_EPOCHS", "TOO_FEW"])
print("ALL tested, by G_RVS bin and set (fraction DARK_CONSISTENT):")
for s in ["control", "candidate"]:
    for lo, hi in [(0, 12), (12, 12.5), (12.5, 20)]:
        x = d[tested & (d.set == s) & d.grvs.between(lo, hi, inclusive="left")]
        print(f"  {s:9s} G_RVS {lo}-{hi}: n={len(x):3d}  " + ", ".join(f"{k} {n}" for k, n in x.verdict.value_counts().items()))
b = d[tested & (d.grvs <= 12)]
print("\nv2 (G_RVS <= 12):")
print(pd.crosstab([b.set, b.solution_type], b.verdict).to_string())
c = b[b.set == "control"]
print(f"VALIDATION v2: {int((c.verdict == 'DARK_CONSISTENT').sum())}/{len(c)} controls DARK_CONSISTENT")
pd.set_option("display.width", 250)
cols = ["source_id", "solution_type", "period", "eccentricity", "grvs", "gmag", "abs_g", "bp_rp", "n_epochs", "K_obs", "K_pred", "K_ratio",
        "chi2_red", "dphase_peri", "m1_used", "M2_dark", "robust2s", "verdict"]
cand = b[b.set == "candidate"].sort_values(["verdict", "period"])
print(cand[cols].round(3).to_string(index=False))
cand.to_csv("results/cc_rvtest_v2.csv", index=False)
print("DONE")
