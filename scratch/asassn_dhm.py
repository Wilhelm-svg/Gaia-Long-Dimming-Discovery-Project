"""ASAS-SN quarter-year medians per band, offsets per camera. Usage: asassn_dhm.py [source_id name ...]"""
import sys
sys.path.insert(0, "src")
import asassn

args = sys.argv[1:] or ["5923890272191591680", "Gaia20dhm", "6099341507268272384", "Gaia19dpn"]
for sid, name in zip(args[::2], args[1::2]):
    d = asassn.clean(asassn.fetch(int(sid)))
    print(name, len(d), "clean epochs", d.groupby(["band", "camera"]).size().to_dict() if len(d) else "")
    if not len(d):
        continue
    d["dm"] = d.mag - d.groupby(["band", "camera"]).mag.transform("median")
    d["yr"] = 1858.87 + d.mjd / 365.25
    d["bin"] = (d.yr * 4).round() / 4
    print(d.groupby(["band", "bin"]).dm.agg(["size", "median"]).round(2).unstack(0).to_string())
    print("raw median mag per band/camera:", d.groupby(["band", "camera"]).mag.median().round(2).to_dict())
print("DONE")
