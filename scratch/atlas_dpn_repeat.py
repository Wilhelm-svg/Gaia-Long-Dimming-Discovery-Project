import sys
from types import SimpleNamespace
import numpy as np
sys.path.insert(0, "src")
import evidence

r = SimpleNamespace(source_id=6099341507268272384, ra=216.992252, dec=-44.891537, g_base=17.43)
w = evidence.event_window_v2("Gaia19dpn")
t, y, _ = evidence.atlas_lc(r, *w)
yr = 2000 + (t - 51544.5) / 365.25
n = {}
for night in np.unique(np.floor(t[(yr > 2024.5)])):
    m = np.floor(t) == night
    n[night] = (np.median(y[m]), m.sum())
faint = {k: v for k, v in n.items() if v[0] > 0.3}
print(f"nights after 2024.5: {len(n)}; nights > 0.3 mag faint: {len(faint)}")
for k, v in sorted(faint.items()):
    print(f"  MJD {k:.0f} ({2000 + (k - 51544.5) / 365.25:.3f}): median {v[0]:.2f} from {v[1]} exposures")
print("window test on 2024.5-2026.9 as if it were an event:",
      evidence.window_test(t, y, 60493.0, 61370.0, exclude=[w]))
print("DONE")
