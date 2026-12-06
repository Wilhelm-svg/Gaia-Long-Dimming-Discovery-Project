"""Independent occulter constraints for Gaia19dpn (re-derives kb/09 sect. 4).

Edge argument: a sharp occulter edge moving at transverse speed v changes the covered fraction of a
uniform disk of radius R at most at rate 2 v R / (pi R^2) = 2 v / (pi R). So v >= (pi R / 2) |dF/dt|,
with F in units of the unocculted flux. Keplerian circular orbit around M: a = G M / v^2, P = sqrt(a^3/M).
Recurrence: no comparable event in the Gaia alert light curve (to 2024.0) or NEOWISE visits (to 2024.5).
"""
import numpy as np
import pandas as pd

G, MSUN, RSUN, AU = 6.674e-11, 1.989e30, 6.957e8, 1.496e11
R, M = 0.58 * RSUN, 0.552 * MSUN  # FLAME radius and mass (kb/09 sect. 2.2)
d = pd.read_parquet("data/lc/6099341507268272384.parquet")
d = d[np.isfinite(d.g_mag)].sort_values("g_obs_time").reset_index(drop=True)
F = 10 ** (-0.4 * (d.g_mag - 17.43))  # flux relative to baseline G 17.43
t = d.g_obs_time.to_numpy() * 86400.0
rate = np.abs(np.diff(F)) / np.diff(t)
ok = np.diff(t) < 0.5 * 86400  # same-day pairs only
i = np.argmax(np.where(ok, rate, 0))
dFdt = rate[i]
v = np.pi * R / 2 * dFdt
print(f"steepest same-day flux change: {np.diff(F)[i]:+.3f} of baseline in {np.diff(t)[i] / 3600:.2f} h "
      f"(G {d.g_mag[i]:.2f} -> {d.g_mag[i + 1]:.2f}) -> v >= {v / 1e3:.1f} km/s")
a = G * M / v ** 2
P = np.sqrt((a / AU) ** 3 / (M / MSUN))
print(f"circular orbit at that speed: a <= {a / AU:.2f} au, P <= {P:.1f} yr")
# Event span from the alert light curve
al = pd.read_csv("data/alert_lc/Gaia19dpn.csv", comment="#", header=None, skiprows=2, names=["date", "jd", "mag"])
al["mag"] = pd.to_numeric(al.mag, errors="coerce")
al = al.dropna()
al["yr"] = 2000.0 + (al.jd - 2451545.0) / 365.25
faint = al[al.mag > 17.43 + 0.1]
t0, t1 = faint.yr.min(), faint.yr.max()
print(f"event (G > baseline + 0.1): {t0:.2f} to {t1:.2f}, duration {t1 - t0:.2f} yr; last alert epoch {al.yr.max():.2f}")
# Baseline coverage after the event: alert epochs and NEOWISE visits at baseline
cover = list(al[(al.yr > t1 + 0.05)].yr) + [2020.10, 2020.54, 2021.10, 2021.55, 2022.10, 2022.54, 2023.10, 2023.54, 2024.10, 2024.54]
cover += list(al[(al.yr < t0 - 0.05)].yr)
allowed = []
for p in np.arange(1.0, 12.0, 0.01):
    # any repeat k*P (k = +-1, +-2) that would put a baseline epoch inside a copy of the event is excluded
    bad = any((t0 + k * p - 0.02 <= c <= t1 + k * p + 0.02) for c in cover for k in (-2, -1, 1, 2))
    if not bad:
        allowed.append(round(p, 2))
allowed = np.array(allowed)
runs = np.split(allowed, np.where(np.diff(allowed) > 0.011)[0] + 1) if len(allowed) else []
print("periods not excluded by baseline coverage (yr):", [(r[0], r[-1]) for r in runs if len(r)])
print(f"combined with P <= {P:.1f} yr:", [(r[0], min(r[-1], round(P, 2))) for r in runs if len(r) and r[0] <= P])
print("DONE")
