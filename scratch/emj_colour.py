"""Gaia20emj: ZTF same-night colour slopes during the fade (grey vs dust), event timing and shape.
ISM dust (Schlafly & Finkbeiner 2011 PS1 coefficients, kb/07): dg/dr ~ 1.40, di/dr ~ 0.72; grey: 1 and 1."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
from deep_vet import ztf_lc

z = ztf_lc(139780157325418240, 42.817051315627154, 33.95616688685477)
z = z.assign(night=np.floor(z.mjd).astype(int), yr=2000.0 + (z.mjd - 51544.5) / 365.25)
n = z.groupby(["night", "filtercode"]).mag.median().unstack()
base = n[(n.index < 59000) | (n.index > 59900)].median()
d = n - base
rng = np.random.default_rng(0)
for b in ("zg", "zi"):
    p = d[["zr", b]].dropna()
    if len(p) < 10:
        continue
    sl = np.polyfit(p.zr, p[b], 1)[0]
    bs = [np.polyfit(p.zr.values[i], p[b].values[i], 1)[0] for i in (rng.integers(0, len(p), len(p)) for _ in range(1000))]
    deep = p[p.zr > 0.5]
    print(f"d{b}/dzr = {sl:.3f} +- {np.std(bs):.3f} from {len(p)} nights ({len(deep)} with dr > 0.5); "
          f"median ratio in deep nights {np.median(deep[b] / deep.zr):.3f}")
r = z[z.filtercode == "zr"].sort_values("mjd")
b0 = r[(r.mjd < 59000)].mag.median()
r = r.assign(dr=r.mag - b0)
faint = r[r.dr > 0.3]
print(f"zr baseline {b0:.3f}; faint (dr > 0.3) from {faint.yr.min():.3f} to {faint.yr.max():.3f} "
      f"({faint.yr.max() - faint.yr.min():.2f} yr); max dr {r.dr.max():.2f}")
m = r.groupby((r.yr * 12).astype(int) / 12).dr.median()
print("zr monthly median dr during 2020.0-2023.0:")
print(m[(m.index > 2020.0) & (m.index < 2023.0)].round(2).to_string())
inner = r[(r.yr > 2020.7) & (r.yr < 2021.8)]
print(f"bottom 2020.7-2021.8: median dr {inner.dr.median():.3f}, robust sd {1.4826 * (inner.dr - inner.dr.median()).abs().median():.3f}, "
      f"baseline robust sd {1.4826 * (r[r.mjd < 59000].dr).abs().median():.3f}, n {len(inner)}")
print("DONE")
