"""Gaia19dss: compare its IPHAS DR2 (r-Ha vs r-i) and VPHAS+ DR2 (r-Ha vs r-i; u-g vs g-r) colours with the
field-star locus within 3 arcmin (same sightline). Field locus = quadratic fit over the colour range of field
stars (target and anything within 1.5" excluded), residual scatter = robust sigma. Reports the target
residual, its significance, and the fraction of field stars with a residual at least as large.
Output scratch/kb07_iphas_out.txt"""
import numpy as np, pandas as pd
import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier
ra, dec = 286.03471, 2.14247
c = SkyCoord(ra, dec, unit="deg")
out = open("scratch/kb07_iphas_out.txt", "w")
def test(f, x, y, tx, ty, label, lo, hi, sign):
    f = f[(f[x] > lo) & (f[x] < hi)]
    for _ in range(3):  # iterative 3-sigma clipped quadratic locus
        p = np.polyfit(f[x], f[y], 2)
        res = f[y] - np.polyval(p, f[x])
        sd = 1.4826 * np.median(np.abs(res - np.median(res)))
        keep = np.abs(res) < 3 * sd
        if keep.all(): break
        f = f[keep]
    res_all = res
    tr = ty - np.polyval(p, tx)
    frac = (sign * res_all >= sign * tr).mean() * 100
    out.write(f"{label}: N field={len(f)} in {lo}<{x}<{hi}; locus at target {x}={tx:.2f}: {np.polyval(p, tx):.3f}; "
              f"target {y}={ty:.2f}; residual={tr:+.3f} = {tr / sd:+.1f} x robust sd ({sd:.3f}); field fraction as extreme: {frac:.1f}%\n")
v = Vizier(columns=["**", "+_r"], row_limit=20000, timeout=240, vizier_server="vizier.cfa.harvard.edu")
t = v.query_region(c, radius=180 * u.arcsec, catalog="II/321/iphas2")[0].to_pandas()
f = t[(t._r > 1.5) & (t.r < 19.5) & (t.r > 13) & t.rmha.notna() & t.rmi.notna() & (t.mergedClass == -1) & (t.rErr < 0.05)]
out.write(f"IPHAS rows {len(t)}, usable field stars {len(f)}\n")
test(f, "rmi", "rmha", 0.67, 0.48, "IPHAS DR2 r-Ha vs r-i (epoch 2007-06)", 0.3, 1.6, +1)
t = v.query_region(c, radius=180 * u.arcsec, catalog="II/341/vphasp")[0].to_pandas()
t = t.rename(columns={"u-g": "ug", "g-r2": "gr", "r-i": "ri", "r-ha": "rha"})
t = t[(t._r > 1.5) & (t.fPrimary == 1)] if "fPrimary" in t else t[t._r > 1.5]
out.write(f"VPHAS rows (primary, excl. target) {len(t)}\n")
test(t[t.rha.notna() & t.ri.notna() & (t.rmag < 19.5)], "ri", "rha", 0.63, 0.62, "VPHAS+ DR2 r-Ha vs r-i", 0.3, 1.6, +1)
test(t[t.ug.notna() & t.gr.notna() & (t.e_umag < 0.1)], "gr", "ug", 1.02, -0.58, "VPHAS+ DR2 u-g vs g-r (UV excess = negative residual)", 0.4, 2.0, -1)
out.write("VPHAS epochs of target: see MJDu/MJDHa columns in II/341 (not printed)\n")
out.close()
print("DONE")
