"""#51 follow-up: the DR4 WR-class candidates that ESP-ELS (an independent XP-spectrum module) also calls
WN/WC, checked against the 7th Galactic WR catalogue (III/215) and the registry's other Galactic WR tables via
the VizieR mirrors. Controls: SIMBAD-known WR-class stars with ESP-ELS WR labels."""
import sys
sys.path.insert(0, "src")
import pandas as pd
from vizier import VizierError, cone

CATS = ["III/215", "J/AJ/143/149", "J/MNRAS/488/1282", "J/ApJ/902/62"]
a = pd.read_csv("results/ap_check.csv", dtype={"source_id": "int64"})
w = a[(a.cls == "WR") & a.wr_els]
t = pd.concat([w[w.role == "candidate"], w[w.role == "control"].head(15)])
rows = []
for r in t.itertuples():
    res = {"source_id": r.source_id, "role": r.role, "gmag": r.gmag, "bp_rp": r.bp_rp, "l": r.l, "b": r.b,
           "els": r.classlabel_espels, "p_wc": r.classprob_espels_wcstar, "p_wn": r.classprob_espels_wnstar}
    for c in CATS:
        try:
            res[c] = "MATCH" if len(cone(c, r.ra, r.dec, 5.0)) else "NONE"
        except VizierError as e:
            res[c] = "ERROR"
    rows.append(res)
d = pd.DataFrame(rows)
d["any"] = (d[CATS] == "MATCH").any(axis=1)
d.to_csv("results/wr_check.csv", index=False)
pd.set_option("display.width", 220)
print(d.round(2).to_string(index=False))
print(d.groupby("role")["any"].agg(["sum", "count"]).to_string())
print("DONE")
