"""Trial #61: can the astrometric orbit alone predict the shape and phase of the RV curve?

#55's periastron-time comparison scattered even for controls. Two likely causes: (1) for near-circular
orbits the periastron time is undefined, so compare whole curves, not T_p; (2) astrometry-only solutions
have a (omega, Omega) +-180 deg ambiguity, so the predicted RV curve may be flipped in sign.
For each star with cached DR4 epoch RVs (17 candidates + 40 luminous baseline binaries of #57):
  fitted curve  f(t) = Keplerian fit to Gaia RVs with P, e fixed (gamma removed)
  astro curve   s(t) = cos(nu_a(t) + omega_a) + e cos(omega_a), T_p = t_periastron + 2191.5 (J2016 -> J2010 days)
  r = Pearson correlation of f and s over 500 times spanning one period.
Pre-registered (docs/trial_log.md #61): RESOLVED if >= 80% of stars with a detected RV orbit (p < 1e-4) have
|r| > 0.9; the sign rule is then read from the data (all +, all -, or mixed = the 180-deg ambiguity).
"""
import sys

import numpy as np
import pandas as pd
from scipy.stats import chi2

sys.path.insert(0, "src")
from cc_rvtest import fit_fixed  # noqa: E402
from desi_orbit_check import model, refine  # noqa: E402
from gaia_time import J2016_MJD, J2010_MJD  # noqa: E402
from rv_kepler import kepler_E  # noqa: E402
from triple_test import rv_epochs_dl  # noqa: E402

import tap  # noqa: E402

J2016 = J2016_MJD - J2010_MJD  # 2191.5
t3 = pd.read_csv("results/triple_test.csv", dtype={"source_id": "int64"})[["source_id", "set", "period", "eccentricity"]]
ids = ",".join(map(str, t3.source_id))
o = tap.query(f"SELECT source_id, t_periastron, arg_periastron, inclination, eccentricity AS e_a FROM gaiadr4.nss_two_body_orbit "
              f"WHERE solution_type = 'Orbital' AND source_id IN ({ids})", name="t61_orb", timeout=300)
d = t3.merge(o, on="source_id")
rows = []
for r in d.itertuples():
    f = f"data/cache/datalink/EPOCH_PARAMETERS_RVS_SINGLE_{r.source_id}.parquet"
    try:
        t, v, s = rv_epochs_dl(pd.read_parquet(f))
    except FileNotFoundError:
        continue
    if len(v) < 8:
        continue
    P, e = r.period, r.eccentricity
    w = 1 / s ** 2
    chi0 = float(np.sum(w * (v - np.sum(w * v) / w.sum()) ** 2))
    _, par = fit_fixed(t, v, s, P, e)
    p0 = refine(list(par), t, v, s, P, e)
    chi1 = float(np.sum(((model(p0, t, P, e) - v) / s) ** 2))
    pval = float(chi2.sf(chi0 - chi1, 3))
    tt = np.linspace(0, P, 500, endpoint=False) + t.min()
    fc = model(p0, tt, P, e) - p0[0]
    M = 2 * np.pi * (((tt - (r.t_periastron + J2016)) / P) % 1.0)
    E = kepler_E(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    om = np.radians(r.arg_periastron)
    sc = np.cos(nu + om) + e * np.cos(om)
    rr = float(np.corrcoef(fc, sc)[0, 1])
    rows.append({"source_id": r.source_id, "set": r.set, "P": P, "e": e, "p_orbit": pval, "r": rr})
x = pd.DataFrame(rows)
x.to_csv("results/astro_phase.csv", index=False)
det = x[x.p_orbit < 1e-4]
print(f"{len(x)} stars, {len(det)} with detected RV orbits")
print(f"|r| > 0.9: {(det.r.abs() > 0.9).sum()}/{len(det)} ({(det.r.abs() > 0.9).mean():.0%}); "
      f"r > 0.9: {(det.r > 0.9).sum()}, r < -0.9: {(det.r < -0.9).sum()}")
print(f"-> {'RESOLVED' if (det.r.abs() > 0.9).mean() >= 0.8 else 'NOT RESOLVED'}")
print(det.groupby("set").r.describe().round(2).to_string())
print(det.sort_values("r").round(3).to_string(index=False))
print("DONE")
