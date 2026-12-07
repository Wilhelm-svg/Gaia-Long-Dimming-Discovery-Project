"""#62 post hoc: why did only 12/29 controls pass? Split by G_RVS and solution type; show verdicts, snr, ratio."""
import pandas as pd

pd.set_option("display.width", 250)
r = pd.read_csv("results/phase_rvtest.csv", dtype={"source_id": "int64"})
c = r[(r.set == "control") & r.snr.notna()].copy()
c["band"] = pd.cut(c.grvs, [0, 12, 12.5, 14], labels=["<=12", "12-12.5", ">12.5"])
print(pd.crosstab([c.band, c.solution_type], c.verdict).to_string())
print(c.sort_values("grvs")[["source_id", "solution_type", "grvs", "period", "n_epochs", "K", "sK", "snr", "K_pred", "ratio",
                             "chi2_red", "verdict"]].round(2).to_string(index=False))
old = pd.read_csv("results/cc_rvtest.csv", dtype={"source_id": "int64"})[["source_id", "verdict"]].rename(columns={"verdict": "v55"})
x = r[r.set == "candidate"].merge(old, on="source_id", how="left")
print(pd.crosstab(x.verdict, x.v55).to_string())
dc = x[x.verdict == "DARK_CONFIRMED"]
print("candidates DARK_CONFIRMED with snr >= 5 that are NOT among the 17 of #55:",
      len(set(dc.source_id) - set(pd.read_csv("results/cc_dark_confirmed.csv").source_id)))
print("DONE")
