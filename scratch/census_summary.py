"""Summarise results/alert_census.csv: label counts, sanity checks on known objects, shortlist."""
import pandas as pd

d = pd.read_csv("results/alert_census.csv", dtype={"source_id": "int64"})
pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 60)
print("rows", len(d))
print(d.triage.value_counts().to_string())
print(pd.crosstab(d.triage, d.Class.fillna("NaN")).to_string())
print(pd.crosstab(d.triage, d.colour).to_string())
# Sanity: the three vetted leads and Gaia17bpp (if in window)
known = {"Gaia17akq": "SINGLE_EVENT (one 2.5-yr event)", "Gaia19apf": "REPEATER (several low states)",
         "Gaia19dss": "LONG_STATE (5-yr low state, recovers 2024-25)", "Gaia17bpp": "LONG_STATE (> DR4 baseline)",
         "Gaia19cvt": "?", "Gaia18dhi": "?", "Gaia19axx": "REPEATER (fades 2018-19 and 2020-22)"}
cols = ["Name", "triage", "colour", "depth", "faint_span_d", "n_episodes", "asym_m", "starts_faint", "ends_faint", "n_g"]
print("\nSanity checks (expected from manual vetting / kb07):")
for n, exp in known.items():
    r = d[d.Name == n]
    print(f"  {n:10s} expected {exp:45s} got {r[cols[1:]].to_dict('records')[0] if len(r) else 'NOT IN CENSUS'}")
short = d[d.triage.isin(["SINGLE_EVENT"]) & (d.depth >= 1.0) & ~d.blue_subMS.fillna(False)]
short = short.sort_values("depth", ascending=False)
print(f"\nSINGLE_EVENT, depth >= 1, not CV-like: {len(short)}")
print(short[["Name", "Class", "best_class", "gmag", "bp_rp", "abs_g", "dec", "b", "depth", "faint_span_d", "colour", "Comment"]].to_string(index=False))
print("\nLONG_STATE, depth >= 1:", int(((d.triage == "LONG_STATE") & (d.depth >= 1)).sum()))
print("DONE")
