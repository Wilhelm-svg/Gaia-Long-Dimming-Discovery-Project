"""TESS check for Gaia19dpn: is the 2019 event (and its hour-scale structure) seen in Sector 11,
and absent in later sectors when Gaia says the star was at baseline?"""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tess

sid, ra, dec = 6099341507268272384, 216.992252, -44.891537
cs = tess.cutouts(sid, ra, dec)
print("sectors:", sorted(cs))
fig, axes = plt.subplots(len(cs), 1, figsize=(11, 2.6 * len(cs)), squeeze=False)
for ax, (s, (t, cube, q, w)) in zip(axes[:, 0], sorted(cs.items())):
    d = tess.photometry(t, cube, q, w, ra, dec)
    g = tess.summarise(d, 6.0)
    ctrl = [c for c in g.columns if c.startswith("ctrl") and c.endswith("_n")]
    rms_t = np.nanstd(g.target_n)
    rms_c = [np.nanstd(g[c]) for c in ctrl]
    p = lambda v: f"{v:.4f}"
    print(f"sector {s}: {len(d)} good cadences, BTJD {d.btjd.min():.1f}-{d.btjd.max():.1f}; "
          f"6-h binned rms target {p(rms_t)}, controls {', '.join(p(x) for x in rms_c)}; "
          f"target range {np.nanmin(g.target_n):.3f}-{np.nanmax(g.target_n):.3f}; median target flux {np.nanmedian(d.target):.1f} e/s, bkg {np.nanmedian(d.bkg):.1f}")
    ax.plot(g.btjd, g.target_n, "k.-", ms=3, label="target")
    for c in ctrl:
        ax.plot(g.btjd, g[c], ".", ms=2, alpha=0.5)
    ax.set_title(f"Gaia19dpn TESS sector {s} (6-h bins; grey = control apertures)", fontsize=8)
    ax.legend(fontsize=7)
fig.tight_layout()
fig.savefig("results/tess_gaia19dpn.png", dpi=100)
print("DONE")
