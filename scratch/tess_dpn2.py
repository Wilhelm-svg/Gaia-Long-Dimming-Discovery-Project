"""Gaia19dpn TESS: absolute aperture fluxes per sector for target and controls (is the sector-11
deficit specific to the target?), plus the expected drop from Gaia's G during sector 11."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
import tess, alert_lc

sid, ra, dec = 6099341507268272384, 216.992252, -44.891537
rows = []
for s, (t, cube, q, w) in sorted(tess.cutouts(sid, ra, dec).items()):
    d = tess.photometry(t, cube, q, w, ra, dec)
    # robust: median over the sector, and median after rejecting the worst-scattered-light half (by bkg)
    calm = d[d.bkg <= d.bkg.median()]
    row = {"sector": s, "n": len(d), "btjd0": round(d.btjd.min(), 1), "bkg_med": round(d.bkg.median(), 1)}
    for c in ["target", "ctrl0", "ctrl1", "ctrl2", "ctrl3"]:
        row[c] = round(d[c].median(), 1)
        row[c + "_calm"] = round(calm[c].median(), 1)
    rows.append(row)
r = pd.DataFrame(rows).set_index("sector")
pd.set_option("display.width", 250)
print(r.to_string())
ref = r.loc[[38, 65]].mean()
print("\nratio sector 11 / mean(38, 65), calm half:")
for c in ["target", "ctrl0", "ctrl1", "ctrl2", "ctrl3"]:
    print(f"  {c}: {r.loc[11, c + '_calm'] / ref[c + '_calm']:.3f}")
a = alert_lc.fetch("Gaia19dpn")
btjd = a.g_obs_time + 2455197.5 - 2457000.0
m = (btjd > 1560) & (btjd < 1660)
print("\nGaia G around sector 11 (BTJD 1600-1624):")
print(pd.DataFrame({"btjd": btjd[m].round(1), "G": a.g_mag[m]}).to_string(index=False))
print("baseline G 17.43; expected target flux factor at dG: 0.5 -> 0.63, 0.7 -> 0.52")
print("DONE")
