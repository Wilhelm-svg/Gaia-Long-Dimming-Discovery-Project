"""Provisional (channel validation #27 still running): SkyMapper vs Gaia for Gaia17akq."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
import skymapper

sid, ra, dec = 5959498364248569088, 260.52216, -42.45834
lc = pd.read_parquet(f"data/lc/{sid}.parquet")
ok = np.isfinite(lc.g_mag)
sm = skymapper.fetch(sid, ra, dec)
print(sm[["filter", "mjd", "mag_psf", "e_mag_psf", "flags"]].sort_values("mjd").to_string())
res, pairs = skymapper.compare(sm, lc.g_obs_time[ok].to_numpy(), lc.g_mag[ok].to_numpy())
print(res)
print(pairs.to_string())
# Context: what Gaia did around each SkyMapper epoch
t = lc.g_obs_time[ok].to_numpy(); g = lc.g_mag[ok].to_numpy(); o = np.argsort(t); t, g = t[o], g[o]
for r in sm.sort_values("mjd").itertuples():
    tt = r.mjd + skymapper.MJD_TO_JD - skymapper.GAIA_T0
    j = np.searchsorted(t, tt)
    lo = f"{t[j-1]:.0f}:{g[j-1]:.2f}" if j > 0 else "-"
    hi = f"{t[j]:.0f}:{g[j]:.2f}" if j < len(t) else "-"
    print(f"SM {r.filter} t={tt:.0f} mag={r.mag_psf:.2f}   Gaia before {lo}  after {hi}")
print("DONE")
