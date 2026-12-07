"""APOGEE (SkyServer) and LAMOST DR6 (GAVO) epochs for the 17 RV-confirmed dark-companion candidates (#55),
using src/ext_rv.py's query helpers. Descriptive input for #59/#60. Output: results/ext_rv17_epochs.csv."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
from ext_rv import R, gavo, sky  # noqa: E402

c = pd.read_csv("results/cc_dark_confirmed.csv", dtype={"source_id": "int64"})
pos = pd.read_parquet("data/dr4_nss_astro.parquet", columns=["source_id", "ra", "dec"]).drop_duplicates("source_id")
c = c.merge(pos, on="source_id")
ep, status = [], []
for r in c.itertuples():
    st = {"source_id": r.source_id, "grvs": r.grvs}
    dw = R / max(np.cos(np.radians(r.dec)), 0.05)
    try:
        a = sky(f"SELECT apogee_id, nvisits FROM apogeeStar WHERE ra BETWEEN {r.ra - dw} AND {r.ra + dw} "
                f"AND dec BETWEEN {r.dec - R} AND {r.dec + R}")
        st["apogee"] = int(a.nvisits.max()) if len(a) else 0
        if len(a):
            v = sky(f"SELECT mjd, vhelio, vrelerr FROM apogeeVisit WHERE apogee_id = '{a.iloc[0].apogee_id}'")
            ep += [{"source_id": r.source_id, "survey": "APOGEE", "mjd": x.mjd, "rv": x.vhelio, "e_rv": x.vrelerr} for x in v.itertuples()]
    except RuntimeError as e:
        st["apogee"] = f"ERROR {e}"
    for tab in ("lamost6.ssa_mrs", "lamost6.ssa_lrs"):
        rv = "rv_br1, rv_br1_err" if tab.endswith("mrs") else "ssa_redshift * 299792.458 AS rv_br1, z_err * 299792.458 AS rv_br1_err"
        try:
            l = gavo(f"SELECT ssa_dateobs AS mjd, {rv} FROM {tab} WHERE 1=CONTAINS(ssa_location, CIRCLE('ICRS', {r.ra}, {r.dec}, {R}))")
            st[tab] = len(l)
            ep += [{"source_id": r.source_id, "survey": tab.split(".")[1], "mjd": x.mjd, "rv": x.rv_br1, "e_rv": x.rv_br1_err}
                   for x in l.itertuples()]
        except RuntimeError as e:
            st[tab] = f"ERROR {e}"
    status.append(st)
    print(st, flush=True)
e = pd.DataFrame(ep, columns=["source_id", "survey", "mjd", "rv", "e_rv"])
e.to_csv("results/ext_rv17_epochs.csv", index=False)
print(e.to_string(index=False))
print("DONE")
