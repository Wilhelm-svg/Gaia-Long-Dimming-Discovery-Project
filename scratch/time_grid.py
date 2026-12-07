import sys, time
sys.path.insert(0, "src")
import numpy as np
import rv_kepler as k
t = np.sort(np.random.uniform(0, 1700, 14)); v = np.random.normal(0, 10, 14); e = np.ones(14)
f = np.arange(1 / 2000, 2, 1 / 17000)
t0 = time.time(); k.grid(t, v, e, f, [0.0]); print("24 combos", time.time() - t0, "s", flush=True)
print("DONE")
