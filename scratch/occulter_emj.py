"""Gaia20emj occulter limits from ZTF r (same method as scratch/occulter_dpn.py, with Kenworthy &
Mamajek 2015 eq. 1 limb darkening). Stellar parameters: Mamajek dwarf table near (BP-RP)0 2.02,
M_G 9.0: about M1V-M1.5V, R ~0.47 R_sun, M ~0.50 M_sun [assumed from the table; not fitted]."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
from deep_vet import ztf_lc

G, MSUN, RSUN, AU = 6.674e-11, 1.989e30, 6.957e8, 1.496e11
R, M, u = 0.47 * RSUN, 0.50 * MSUN, 0.6
ld = (12 - 12 * u + 3 * np.pi * u) / (12 - 4 * u)
z = ztf_lc(139780157325418240, 42.817051315627154, 33.95616688685477)
r = z[z.filtercode == "zr"].assign(night=lambda d: np.floor(d.mjd).astype(int))
n = r.groupby("night").agg(mjd=("mjd", "mean"), mag=("mag", "median"), err=("magerr", "median"), k=("mag", "size")).reset_index()
base = n[n.mjd < 59000].mag.median()
n["F"] = 10 ** (-0.4 * (n.mag - base))
n["Ferr"] = n.F * 0.921 * n.err / np.sqrt(n.k)
dt = np.diff(n.mjd.to_numpy()) * 86400
dF = np.diff(n.F.to_numpy())
sig = np.abs(dF) / np.hypot(n.Ferr.to_numpy()[1:], n.Ferr.to_numpy()[:-1])
ok = (np.diff(n.mjd.to_numpy()) < 3.5) & (sig > 5)  # consecutive nights, significant change
rate = np.where(ok, np.abs(dF) / dt, 0)
i = int(np.argmax(rate))
v = np.pi * R * rate[i] / (2 * ld)
print(f"baseline r {base:.3f}; steepest significant night-to-night change: {dF[i]:+.3f} of baseline flux in "
      f"{dt[i] / 86400:.2f} d at MJD {n.mjd[i]:.1f} ({sig[i]:.1f} sigma) -> v >= {v / 1e3:.2f} km/s")
a = G * M / v ** 2
P = np.sqrt((a / AU) ** 3 / (M / MSUN))
print(f"circular orbit about the star at that speed: a <= {a / AU:.1f} au, P <= {P:.0f} yr")
faint = n[n.F < 0.8]
t0, t1 = faint.mjd.min(), faint.mjd.max()
yr = lambda m: 2000.0 + (m - 51544.5) / 365.25
print(f"event (flux < 0.8): {yr(t0):.2f} to {yr(t1):.2f} = {(t1 - t0) / 365.25:.2f} yr")
print(f"chord at v_min over the event: {v * (t1 - t0) * 86400 / AU:.2f} au")
print("DONE")
