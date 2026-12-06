"""ASAS-SN on Gaia20dhm (lead) and Gaia19dpn (control): half-year medians per band, offsets per camera."""
import sys
sys.path.insert(0, "src")
import pandas as pd
import asassn

for name, sid in [("Gaia20dhm", 5923890272191591680), ("Gaia19dpn", 6099341507268272384)]:
    d = asassn.clean(asassn.fetch(sid))
    print(name, len(d), "clean epochs", d.groupby(["band", "camera"]).size().to_dict() if len(d) else "")
    if not len(d):
        continue
    d["dm"] = d.mag - d.groupby(["band", "camera"]).mag.transform("median")
    d["yr"] = 1858.87 + d.mjd / 365.25
    d["bin"] = (d.yr * 4).round() / 4
    print(d.groupby(["band", "bin"]).dm.agg(["size", "median"]).round(2).unstack(0).to_string())
print("DONE")
