"""Trial #33a diagnostic (no rule change): which null trials falsely confirm, and how well Gaia
constrained the star at the null epoch (gap between bracketing Gaia epochs, fraction of faint epochs)."""
import pandas as pd

d = pd.read_csv("results/skymapper_validation_t33.csv")
n = d[d.null_verdict.notna()]
n = n.assign(false_conf=n.null_verdict == "SM_CONFIRMS")
print(n.groupby("false_conf")[["null_gap_d", "frac_faint"]].describe().round(2).T.to_string())
print(n[n.false_conf][["Name", "null_gap_d", "frac_faint", "verdict"]].to_string(index=False))
for g in (30, 60, 100):
    m = n[n.null_gap_d <= g]
    print(f"null epochs with Gaia gap <= {g} d: {len(m)} trials, false confirmations {int(m.false_conf.sum())}")
print("DONE")
