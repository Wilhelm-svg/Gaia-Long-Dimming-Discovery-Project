"""Novelty-first pool: census single events, depth >= 1 mag, with no SIMBAD object within 3"."""
import pandas as pd

pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 55)
for sfx in ("", "_post"):
    c = pd.read_csv(f"results/alert_census{sfx}.csv", dtype={"source_id": "int64"})
    s = pd.read_csv(f"results/alert_census{sfx}_simbad.csv", dtype={"source_id": "int64"})
    d = c.merge(s[["Name", "simbad_status", "simbad_otype"]], on="Name")
    p = d[(d.triage == "SINGLE_EVENT") & (d.depth >= 1) & (d.simbad_status == "NOT_IN_SIMBAD")]
    print(f"===== scope {'dr4' if not sfx else 'post'}: {len(p)} single events >= 1 mag not in SIMBAD")
    cols = ["Name", "Date", "best_class", "gmag", "bp_rp0", "abs_g", "dec", "b", "depth", "faint_span_d", "blue_subMS", "Comment"]
    print(p.sort_values("depth", ascending=False)[[x for x in cols if x in p]].to_string(index=False))
    p.to_csv(f"results/novel_pool{sfx}.csv", index=False)
print("DONE")
