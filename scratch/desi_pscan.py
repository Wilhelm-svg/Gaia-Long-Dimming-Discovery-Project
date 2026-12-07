"""#58 diagnostic (post hoc): the DESI RV missed the extrapolated orbit by 58 km/s. Scan the period around the
astrometric value with Gaia RVs only: which P do the RVs prefer, and how much worse is the Gaia fit at
periods that would put the DESI point on the orbit?"""
import sys

import numpy as np
import pandas as pd

from scipy.optimize import least_squares

sys.path.insert(0, "src")
from cc_rvtest import fit_fixed  # noqa: E402
from rv_kepler import kepler_E  # noqa: E402
from triple_test import rv_epochs_dl  # noqa: E402

SID, RV_DESI, E_DESI, T_DESI, e = 3798169910636154368, 105.780035, 0.277026, 59638.328866 - 55197.0, 0.069  # v1 used 54797 (bug)


def model(p, t, P, e):  # same as desi_orbit_test.py
    g, K, om, ph = p
    E = kepler_E(2 * np.pi * ((t / P + ph) % 1.0), e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return g + K * (np.cos(nu + om) + e * np.cos(om))


def fit(t, v, s, P, e):
    _, (g, K, om, ph) = fit_fixed(t, v, s, P, e)
    return least_squares(lambda p: (model(p, t, P, e) - v) / s, [g, K, om, ph]).x

d = pd.read_parquet(f"data/cache/datalink/EPOCH_PARAMETERS_RVS_SINGLE_{SID}.parquet")
t, v, s = rv_epochs_dl(d)
rows = []
for P in np.arange(47.8, 49.5, 0.01):
    p = fit(t, v, s, P, e)
    chi = float(np.sum(((model(p, t, P, e) - v) / s) ** 2))
    rows.append((P, chi, float(model(p, np.array([T_DESI]), P, e)[0]), p[1]))
r = pd.DataFrame(rows, columns=["P", "chi2", "rv_desi_pred", "K"])
best = r.loc[r.chi2.idxmin()]
print(f"Gaia-RV best P {best.P:.2f} (chi2 {best.chi2:.1f}, {len(v)} epochs), astrometric P 48.63")
ok = r[np.abs(r.rv_desi_pred - RV_DESI) < 3 * np.sqrt(E_DESI ** 2 + 2 ** 2)]
print("periods putting DESI on the orbit (dchi2 vs best):")
print((ok.assign(dchi2=ok.chi2 - best.chi2)).round(2).to_string(index=False))
print("DONE")
