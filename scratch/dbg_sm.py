import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "src"); sys.path.insert(0, "tests")
import skymapper
from test_fades import T, box, _sm
g = 17 + box(1400, 1700, 1.5)
sm = _sm([1000, 1100, 1500, 1600], [16.5, 16.5, 17.8, 17.9])
print(sm)
gt = np.sort(T)
t_sm = sm.mjd.to_numpy(float) + skymapper.MJD_TO_JD - skymapper.GAIA_T0
print("t_sm", t_sm)
j = np.searchsorted(gt, t_sm)
print("gaps", gt[j] - gt[j - 1])
print("dG", np.interp(t_sm, gt, g[np.argsort(T)]) - np.median(g))
print(skymapper.compare(sm, T, g))
print("DONE")
