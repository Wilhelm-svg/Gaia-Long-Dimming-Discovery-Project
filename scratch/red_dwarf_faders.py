"""Red-dwarf faders in the census: M_G > 7.5 and dereddened BP-RP > 1.5 (K7/M dwarfs), any triage.
Light curves by quarter for the ones not in SIMBAD."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
import alert_lc

pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
rows = []
for sfx in ("", "_post"):
    c = pd.read_csv(f"results/alert_census{sfx}.csv", dtype={"source_id": "int64"})
    s = pd.read_csv(f"results/alert_census{sfx}_simbad.csv", dtype={"source_id": "int64"})
    rows.append(c.merge(s[["Name", "simbad_status", "simbad_otype", "simbad_main_id"]], on="Name").assign(scope=sfx or "dr4"))
d = pd.concat(rows, ignore_index=True)
rd = d[(d.abs_g > 7.5) & (d.bp_rp0 > 1.5)]
cols = ["Name", "scope", "triage", "best_class", "simbad_otype", "simbad_main_id", "gmag", "bp_rp0", "abs_g", "parallax",
        "dec", "b", "depth", "faint_span_d", "n_episodes", "Comment"]
print(f"red-dwarf faders: {len(rd)} of {len(d)} census alerts")
print(rd.sort_values("abs_g")[cols].to_string(index=False))
for r in rd[rd.simbad_status == "NOT_IN_SIMBAD"].itertuples():
    a = alert_lc.fetch(r.Name)
    a["yr"] = 2010.0 + a.g_obs_time / 365.25
    q = a.groupby((a.yr * 2).astype(int) / 2).g_mag.agg(["size", "median", "max"]).round(2)
    print(f"\n===== {r.Name} ({r.triage}) G {r.gmag:.2f} M_G {r.abs_g:.2f} plx {r.parallax:.2f}: half-year medians")
    print(q.T.to_string())
rd.to_csv("results/red_dwarf_faders.csv", index=False)
print("DONE")
