"""Gaia19dpn ATLAS with the per-camera reference correction (evidence.atlas_lc); depth vs Gaia."""
import sys
from types import SimpleNamespace
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
import evidence

r = SimpleNamespace(source_id=6099341507268272384, ra=216.992252, dec=-44.891537, g_base=17.43)
w = evidence.event_window_v2("Gaia19dpn")
print("v2 window MJD", [round(x) for x in w], "yr", [round(2000 + (x - 51544.5) / 365.25, 3) for x in w])
t, y, g = evidence.atlas_lc(r, *w)
print(evidence.window_test(t, y, *w))
d = pd.DataFrame({"mjd": t, "dmag": y})
d["yr"] = 2000 + (d.mjd - 51544.5) / 365.25
q = d.groupby((d.yr * 4).astype(int) / 4).dmag.agg(["size", "median"]).round(2)
print(q[(q.index > 2018.5) & (q.index < 2020.6)].T.to_string())
print("2024.5-2026.9 (predicted-repeat window): nights", int(((d.yr > 2024.5) & (d.yr < 2026.9)).sum()),
      "max nightly-median dmag", round(d[(d.yr > 2024.5)].groupby(np.floor(d.mjd)).dmag.median().max(), 2))
print("DONE")
