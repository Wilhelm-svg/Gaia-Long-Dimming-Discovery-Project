import os
import pandas as pd
lines = open("logs/cc55.out", encoding="utf-8", errors="replace").read().splitlines()
start = next((i for i, l in enumerate(lines) if l.startswith("verdict") or "VALIDATION" in l), None)
print("log lines", len(lines), "results section at", start)
for l in lines[-6:]:
    print("TAIL:", l[:200])
if os.path.exists("results/cc_rvtest.csv"):
    d = pd.read_csv("results/cc_rvtest.csv", dtype={"source_id": "int64"})
    print(pd.crosstab(d.set, d.verdict).to_string())
    c = d[(d.set == "control") & ~d.verdict.isin(["NO_RV", "NO_EPOCHS", "TOO_FEW"])]
    print("controls tested:", len(c), "DARK_CONSISTENT:", int((c.verdict == "DARK_CONSISTENT").sum()))
    pd.set_option("display.width", 250)
    cols = ["source_id", "set", "period", "eccentricity", "inclination", "grvs", "n_epochs", "med_err", "K_obs", "K_pred",
            "K_ratio", "p_orbit", "chi2_red", "dphase_peri", "verdict"]
    print(d[d.set == "control"][cols].dropna(subset=["n_epochs"]).round(3).to_string(index=False))
    t = d[d.set == "candidate"].dropna(subset=["K_ratio"])
    print("candidate K_ratio quantiles (detected):", t[t.p_orbit < 1e-4].K_ratio.quantile([.1, .25, .5, .75, .9]).round(2).to_dict())
    print(d[(d.set == "candidate") & (d.verdict == "DARK_CONSISTENT")][cols].sort_values("K_pred", ascending=False).round(3).to_string(index=False))
else:
    print("results/cc_rvtest.csv missing")
print("DONE")
