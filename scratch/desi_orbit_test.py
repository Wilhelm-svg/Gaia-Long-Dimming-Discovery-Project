"""Trial #58: does a DESI DR1 RV, taken ~24 cycles after Gaia's last epoch, fall on the orbit that Gaia's own
epoch RVs and astrometry define for the dark-companion candidate 3798169910636154368? (pre-registered in
docs/trial_log.md #58). Tolerance for every comparison: 3 sqrt(sigma_pred^2 + sigma_obs^2 + 2^2) km/s."""
import sys

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

sys.path.insert(0, "src")
from cc_rvtest import fit_fixed  # noqa: E402
from rv_kepler import kepler_E  # noqa: E402
from triple_test import rv_epochs_dl  # noqa: E402

SID, MJD, RV_DESI, E_DESI = 3798169910636154368, 59638.328866, 105.780035, 0.277026
T_DESI = MJD - 55197.0  # obs_time_rv = BJD - 2455197.5 = MJD - 55197 (v1 used 54797: bug, 400 d off)
RNG = np.random.default_rng(58)


def model(p, t, P, e):
    g, K, om, ph = p
    E = kepler_E(2 * np.pi * ((t / P + ph) % 1.0), e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return g + K * (np.cos(nu + om) + e * np.cos(om))


def fit(t, v, s, P, e):
    _, (g, K, om, ph) = fit_fixed(t, v, s, P, e)
    r = least_squares(lambda p: (model(p, t, P, e) - v) / s, [g, K, om, ph])
    return r.x


def predict(t, v, s, P, sP, e, tq, n=300):
    p0 = fit(t, v, s, P, e)
    draws = []
    for _ in range(n):
        i = RNG.integers(0, len(v), len(v))
        Pd = RNG.normal(P, sP)
        try:
            draws.append(model(fit(t[i], v[i], s[i], Pd, e), tq, Pd, e))
        except Exception:
            continue
    draws = np.array(draws)
    return model(p0, tq, P, e), np.std(draws, axis=0), p0


c = pd.read_csv("results/cc_dark_vet.csv", dtype={"source_id": "int64"}).set_index("source_id").loc[SID]
a = pd.read_parquet("data/dr4_nss_astro.parquet")
a = a[(a.source_id == SID) & (a.solution_type == "Orbital")].iloc[0]
P, sP, e = float(a.period), float(a.period_error), float(c.eccentricity)
d = pd.read_parquet(f"data/cache/datalink/EPOCH_PARAMETERS_RVS_SINGLE_{SID}.parquet")
t, v, s = rv_epochs_dl(d)
print(f"P {P:.4f} +- {sP:.4f} d, e {e:.3f}, {len(v)} Gaia epochs t {t.min():.0f}..{t.max():.0f}; DESI t {T_DESI:.1f} "
      f"({(T_DESI - t.max()) / P:.1f} cycles later)")

# code check: fit the first 80% in time, predict the last 20%
k = int(0.8 * len(v))
pr, sp, _ = predict(t[:k], v[:k], s[:k], P, sP, e, t[k:], n=100)
tol = 3 * np.sqrt(sp ** 2 + s[k:] ** 2 + 2 ** 2)
ok = np.abs(v[k:] - pr) < tol
print(f"CODE CHECK: {ok.sum()}/{len(ok)} held-out Gaia epochs within tolerance -> {'PASS' if ok.mean() >= 0.8 else 'FAIL'}")
for a1, b1, c1, d1 in zip(t[k:], v[k:], pr, tol):
    print(f"   t {a1:.1f}: obs {b1:.1f}, pred {c1:.1f}, tol {d1:.1f}")

pred, spred, p0 = predict(t, v, s, P, sP, e, np.array([T_DESI]))
tol = 3 * np.sqrt(spred[0] ** 2 + E_DESI ** 2 + 2 ** 2)
res = RV_DESI - pred[0]
phases = np.linspace(0, P, 2000, endpoint=False)
curve = model(p0, phases, P, e)
frac = np.mean(np.abs(curve - RV_DESI) < tol)
print(f"fit: gamma {p0[0]:.2f}, K {p0[1]:.2f} km/s; orbit RV range {curve.min():.1f}..{curve.max():.1f}")
print(f"DESI {RV_DESI:.2f} +- {E_DESI:.2f}; predicted {pred[0]:.2f} +- {spred[0]:.2f}; residual {res:+.2f}, tolerance {tol:.2f} "
      f"-> {'CONSISTENT' if abs(res) < tol else 'INCONSISTENT'}")
print(f"informativeness: {frac:.0%} of orbital phases would also pass (chance agreement)")
print("DONE")
