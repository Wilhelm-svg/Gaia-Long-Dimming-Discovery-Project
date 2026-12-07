"""Trial #60: do LAMOST DR6 medium-resolution RVs of 3798169910636154368 follow the orbit fitted to Gaia DR4
epoch RVs (P, e from astrometry)? LAMOST MRS (2017-2018) overlaps the Gaia baseline, so this tests the Gaia orbit
itself with an independent spectrograph; DESI (#58) was 25 cycles later.

Pre-registered (docs/trial_log.md #60):
  LAMOST rows grouped into nightly epochs (mean RV, error = max(scatter/sqrt(n), median error)).
  Offset = median(LAMOST - Gaia-orbit prediction) (LAMOST MRS zero point differs from Gaia by a few km/s).
  CONSISTENT if >= 80% of nightly epochs lie within 3 sqrt(sig_pred^2 + e^2 + 5^2) of prediction + offset,
  and |offset| < 15 km/s. Also reported: K fitted to LAMOST alone at fixed P, e (vs Gaia K = 50 km/s).
  If CONSISTENT: the Gaia orbit is confirmed and #58 means the systemic velocity changed (third body) or DESI is
  wrong. If not: the Gaia epoch-RV orbit of this star is unreliable.
"""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "src")
from cc_rvtest import fit_fixed  # noqa: E402
from desi_orbit_check import model, refine  # noqa: E402
from triple_test import rv_epochs_dl  # noqa: E402

SID, P, SP, E = 3798169910636154368, 48.6264, 0.0147, 0.069
RNG = np.random.default_rng(60)
e = pd.read_csv("results/ext_rv17_epochs.csv")
e = e[(e.source_id == SID) & (e.survey == "ssa_mrs") & e.rv.notna() & (e.rv.abs() < 500)].copy()
print(e.to_string(index=False))
e["night"] = np.floor(e.mjd - 0.3)
n = e.groupby("night").agg(mjd=("mjd", "mean"), rv=("rv", "mean"), sd=("rv", "std"), k=("rv", "size"), err=("e_rv", "median"))
n["e"] = np.maximum(n.sd.fillna(0) / np.sqrt(n.k), n.err)
print(n.round(2).to_string())

d = pd.read_parquet(f"data/cache/datalink/EPOCH_PARAMETERS_RVS_SINGLE_{SID}.parquet")
t, v, s = rv_epochs_dl(d)
_, par = fit_fixed(t, v, s, P, E)
p0 = refine(list(par), t, v, s, P, E)
tq = n.mjd.to_numpy() - 55197.0  # v1 used 54797: bug (400 d off)
pred = model(p0, tq, P, E)
draws = []
for _ in range(200):
    i = RNG.integers(0, len(v), len(v))
    Pd = RNG.normal(P, SP)
    draws.append(model(refine(p0, t[i], v[i], s[i], Pd, E), tq, Pd, E))
sp = np.std(np.array(draws), axis=0)
off = float(np.median(n.rv - pred))
tol = 3 * np.sqrt(sp ** 2 + n.e ** 2 + 5 ** 2)
ok = np.abs(n.rv - pred - off) < tol
print(f"Gaia fit: gamma {p0[0]:.1f}, K {abs(p0[1]):.1f}; LAMOST t {tq.min():.0f}..{tq.max():.0f} (Gaia {t.min():.0f}..{t.max():.0f})")
for a, b, c, dd in zip(n.mjd, n.rv, pred + off, tol):
    print(f"   MJD {a:.2f}: LAMOST {b:7.2f}  predicted {c:7.2f}  tol {dd:5.1f}")
print(f"offset {off:+.1f} km/s; {ok.sum()}/{len(ok)} nightly epochs within tolerance -> "
      f"{'CONSISTENT' if ok.mean() >= 0.8 and abs(off) < 15 else 'INCONSISTENT'}")
if len(n) >= 5:
    _, pl = fit_fixed(tq, n.rv.to_numpy(), n.e.to_numpy(), P, E)
    if pl is not None:
        pl = refine(list(pl), tq, n.rv.to_numpy(), n.e.to_numpy(), P, E)
        print(f"LAMOST-only fit at fixed P, e: gamma {pl[0]:.1f}, K {abs(pl[1]):.1f} km/s (Gaia K {abs(p0[1]):.1f}); "
              f"LAMOST RV range {n.rv.max() - n.rv.min():.1f} km/s")
print("DONE")
