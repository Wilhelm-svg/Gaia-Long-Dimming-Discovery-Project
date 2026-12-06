"""Independent re-check of the sub-agent's Gaia17akq numbers from raw DR4 epoch photometry."""
import numpy as np
import pandas as pd

d = pd.read_parquet("data/lc/5959498364248569088.parquet")
print("columns:", list(d.columns))
T0 = 2455197.5  # Gaia time = BJD - 2455197.5
t = d.g_obs_time.to_numpy(float)
yr = 2010.0 + (t + T0 - 2455197.5 - 0) / 365.25  # BJD 2455197.5 = 2010-01-01.0
ok = np.isfinite(d.g_mag)
base = np.nanmedian(d.g_mag[ok & (yr < 2015.9)])
print(f"G epochs: {ok.sum()}, baseline median G (before 2015.9) = {base:.3f}")
for y0 in range(2014, 2021):
    m = ok & (yr >= y0) & (yr < y0 + 1)
    if m.sum():
        print(f"  {y0}: n={m.sum():2d}  G median {np.nanmedian(d.g_mag[m]):.2f}  max {np.nanmax(d.g_mag[m]):.2f}")
# colour slope: RP change vs G change at the same transit, both relative to their baseline medians
both = ok & np.isfinite(d.rp_mag) & np.isfinite(d.bp_mag)
if "rp_flux_over_error" in d:
    both &= (d.rp_flux_over_error > 4) & (d.bp_flux_over_error > 4)
dg = d.g_mag - base
drp = d.rp_mag - np.nanmedian(d.rp_mag[both & (yr < 2015.9)])
dbp = d.bp_mag - np.nanmedian(d.bp_mag[both & (yr < 2015.9)])
clean = both & (np.abs(drp - dg) < 1) & (np.abs(dbp - dg) < 1)
print(f"colour epochs: {both.sum()} with good BP/RP, {clean.sum()} after removing >1 mag band outliers")
x, yrp, ybprp = dg[clean].to_numpy(), drp[clean].to_numpy(), (dbp - drp)[clean].to_numpy()
rng = np.random.default_rng(0)
def slope(x, y):
    return np.polyfit(x, y, 1)[0]
b1 = [slope(x[i], yrp[i]) for i in (rng.integers(0, len(x), len(x)) for _ in range(2000))]
b2 = [slope(x[i], ybprp[i]) for i in (rng.integers(0, len(x), len(x)) for _ in range(2000))]
print(f"dRP/dG = {slope(x, yrp):.3f} +- {np.std(b1):.3f};  d(BP-RP)/dG = {slope(x, ybprp):.3f} +- {np.std(b2):.3f}")
print(f"max dG in colour sample: {x.max():.2f}")
print("DONE")
