"""#61 post hoc (exploratory): find the reference epoch of t_periastron. For a trial reference T0 (days on the
Gaia J2010 scale), T_p = t_periastron + T0; score = median over stars of max(r, -r) (sign ambiguity allowed).
A convention error shows up as one T0 that makes nearly all |r| ~ 1. Scan T0 from -4000 to 4000 d."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
from cc_rvtest import fit_fixed  # noqa: E402
from desi_orbit_check import model, refine  # noqa: E402
from rv_kepler import kepler_E  # noqa: E402
from triple_test import rv_epochs_dl  # noqa: E402
import tap  # noqa: E402

x = pd.read_csv("results/astro_phase.csv", dtype={"source_id": "int64"})
x = x[x.p_orbit < 1e-4]
o = tap.query("SELECT source_id, t_periastron, arg_periastron FROM gaiadr4.nss_two_body_orbit WHERE solution_type = 'Orbital' "
              f"AND source_id IN ({','.join(map(str, x.source_id))})", name="t61d_orb", timeout=300)
x = x.merge(o, on="source_id")
curves = []
for r in x.itertuples():
    t, v, s = rv_epochs_dl(pd.read_parquet(f"data/cache/datalink/EPOCH_PARAMETERS_RVS_SINGLE_{r.source_id}.parquet"))
    _, par = fit_fixed(t, v, s, r.P, r.e)
    p0 = refine(list(par), t, v, s, r.P, r.e)
    tt = np.linspace(0, r.P, 400, endpoint=False) + t.min()
    curves.append((r, tt, model(p0, tt, r.P, r.e) - p0[0]))


def corr(T0, flip_omega=False):
    out = []
    for r, tt, fc in curves:
        M = 2 * np.pi * (((tt - (r.t_periastron + T0)) / r.P) % 1.0)
        E = kepler_E(M, r.e)
        nu = 2 * np.arctan2(np.sqrt(1 + r.e) * np.sin(E / 2), np.sqrt(1 - r.e) * np.cos(E / 2))
        om = np.radians(r.arg_periastron)
        out.append(np.corrcoef(fc, np.cos(nu + om) + r.e * np.cos(om))[0, 1])
    return np.array(out)


grid = np.arange(-4000, 4000.5, 0.5)
med = np.array([np.median(np.abs(corr(T0))) for T0 in grid])
best = grid[np.argmax(med)]
rb = corr(best)
print(f"best T0 = {best:.1f} d: median |r| {med.max():.3f}; |r| > 0.9 for {(np.abs(rb) > 0.9).sum()}/{len(rb)}; "
      f"r > 0.9: {(rb > 0.9).sum()}, r < -0.9: {(rb < -0.9).sum()}")
for T0 in [0.0, 2191.5, -2191.5, best]:
    r0 = corr(T0)
    print(f"  T0 {T0:8.1f}: median |r| {np.median(np.abs(r0)):.3f}, |r| > 0.9: {(np.abs(r0) > 0.9).sum()}/{len(r0)}")
top = np.argsort(med)[::-1][:8]
print("top T0 values:", ", ".join(f"{grid[i]:.1f} ({med[i]:.3f})" for i in top))
print("DONE")
