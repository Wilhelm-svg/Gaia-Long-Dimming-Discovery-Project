"""Preview the partial all-alert scan: how many fading alerts the comment-word census missed,
and which LONG_STATE alerts are really outbursts (asym_m < -0.25 = bursting, Cody+2014)."""
import sys
sys.path.insert(0, "src")
import pandas as pd
from alert_census import triage

d = pd.read_csv("results/alert_scan_partial.csv")
d = d[d.n_g >= 10].copy()
d["triage"] = d.apply(triage, axis=1)
idx = pd.read_csv("data/gaia_alerts_index.csv")[["Name", "AlertMag", "HistoricMag", "Comment"]]
d = d.merge(idx, on="Name", how="left")
c = pd.concat([pd.read_csv("results/alert_census.csv"), pd.read_csv("results/alert_census_post.csv")])
n = d[~d.Name.isin(c.Name)].copy()
L = n[n.triage == "LONG_STATE"].copy()
L["edge"] = L.starts_faint | L.ends_faint
L["burst_m"] = L.asym_m < -0.25
L["alert_brighter"] = L.AlertMag < L.HistoricMag
print(pd.crosstab([L.edge, L.burst_m], L.alert_brighter).to_string())
print("\nexamples, not edge, burst_m:")
print(L[~L.edge & L.burst_m][["Name", "asym_m", "depth", "frac_faint", "Comment"]].head(12).to_string())
print("\nexamples, edge:")
print(L[L.edge][["Name", "asym_m", "depth", "frac_faint", "starts_faint", "ends_faint", "Comment"]].head(12).to_string())
print("\nfrac_faint quantiles of LONG_STATE:", L.frac_faint.quantile([.1, .5, .9]).round(2).to_dict())
print("DONE")
