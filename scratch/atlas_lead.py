"""ATLAS light curve of one lead by quarter-year and filter (c = cyan 420-650 nm, o = orange 560-820 nm),
using evidence.atlas_lc's per-camera reference correction. The c vs o depth ratio tests chromaticity
(ISM-like dust: A_c/A_o ~ 1.3-1.4; grey: 1.0). Usage: atlas_lead.py <Name>"""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
import atlas
import evidence

name = sys.argv[1] if len(sys.argv) > 1 else "Gaia23btd"
pool = evidence.load_pool()
r = pool[pool.Name == name].iloc[0]
d = atlas.clean(atlas.fetch(int(r.source_id), r.ra, r.dec))
print(name, "clean ATLAS epochs", len(d), d.groupby(d.Obs.str[:3]).size().to_dict(), "window", r.w0, r.w1)
fstar = 3631e6 * 10 ** (-0.4 * r.g_base)
cam = d.Obs.str[:3] + d.F
out = (d.MJD < r.w0 - 30) | (d.MJD > r.w1 + 30)
ref = d[out].groupby(cam[out]).uJy.median()
d = d[cam.isin(ref.index)].copy()
d["dm"] = -2.5 * np.log10((1 + (d.uJy - cam[d.index].map(ref)) / fstar).clip(lower=0.01))
d["q"] = ((1858.87 + d.MJD / 365.25) * 4).round() / 4
t = d.groupby(["q", "F"]).dm.median().unstack().round(2)
t["n"] = d.groupby("q").size()
print(t.to_string())
deep = t[(t.get("o", 0) > 0.4)]
if len(deep) and "c" in deep:
    print(f"quarters with o > 0.4: {len(deep)}; median c/o depth ratio {np.nanmedian(deep.c / deep.o):.2f}")
print("DONE")
