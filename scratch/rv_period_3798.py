"""#60 post hoc (exploratory, not pre-registered): at what period do the RVs of 3798169910636154368 vary?
Lomb-Scargle of (a) Gaia DR4 epochs alone, (b) Gaia + LAMOST MRS nights + DESI (instrument offsets assumed 0,
all known to be within a few km/s). Compared with the 48.63 d astrometric period."""
import sys

import numpy as np
import pandas as pd
from astropy.timeseries import LombScargle

sys.path.insert(0, "src")
from triple_test import rv_epochs_dl  # noqa: E402

SID = 3798169910636154368
t, v, s = rv_epochs_dl(pd.read_parquet(f"data/cache/datalink/EPOCH_PARAMETERS_RVS_SINGLE_{SID}.parquet"))
ext_t = np.array([58118.0, 58148.0, 58149.0, 59638.329]) - 55197.0
ext_v = np.array([69.96, 162.62, 163.59, 105.78 + 1.0])
ext_s = np.array([1.41, 1.86, 2.55, 4.3])
f = np.linspace(1 / 1000, 1 / 1.05, 200000)
for name, (tt, vv, ss) in {"Gaia only": (t, v, s),
                           "Gaia+LAMOST+DESI": (np.r_[t, ext_t], np.r_[v, ext_v], np.r_[s, ext_s])}.items():
    ls = LombScargle(tt, vv, ss)
    pw = ls.power(f)
    top = np.argsort(pw)[::-1]
    peaks = []
    for i in top:
        P = 1 / f[i]
        if all(abs(P - q) / q > 0.02 for q, _ in peaks):
            peaks.append((P, pw[i]))
        if len(peaks) == 6:
            break
    p486 = ls.power(1 / 48.6264)
    print(f"{name} ({len(vv)} points): top periods " + ", ".join(f"{P:.3f} d ({p:.2f})" for P, p in peaks)
          + f"; power at 48.63 d: {p486:.2f}; FAP of best {ls.false_alarm_probability(peaks[0][1]):.1e}")
print("Gaia epochs:")
for a, b, c in zip(t, v, s):
    print(f"  {a:8.2f} {b:7.1f} {c:5.1f}")
print("DONE")
