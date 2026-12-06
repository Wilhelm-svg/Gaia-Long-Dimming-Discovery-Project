"""ATLAS forced photometry for the three open leads; half-year summaries relative to each star's baseline.
For Gaia19dpn, also the 2024.5-2026.9 window where a 5.3-6.9 yr circular-orbit repeat would fall."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
import atlas

LEADS = {"Gaia19dpn": (6099341507268272384, 216.992252, -44.891537, (2019.2, 2020.05)),
         "Gaia19bis": (5952026151942675328, 261.180478, -45.750697, (2018.0, 2021.5)),
         "Gaia17akq": (5959498364248569088, 260.522165, -42.458342, (2016.0, 2018.7))}


def yr(mjd):
    return 2000.0 + (mjd - 51544.5) / 365.25


for name, (sid, ra, dec, (e0, e1)) in LEADS.items():
    print(f"===== {name}", flush=True)
    raw = atlas.fetch(sid, ra, dec)
    d = atlas.clean(raw)
    n = atlas.nightly(d)
    n["yr"] = yr(n.mjd)
    print(f"raw rows {len(raw)}, clean {len(d)}, nights {len(n)}; years {n.yr.min():.2f}-{n.yr.max():.2f}")
    print("obs sites (Obs prefix):", d.Obs.str[:3].value_counts().to_dict())
    for f, g in n.groupby("F"):
        base = g[(g.yr < e0) | (g.yr > e1)]
        if len(base) < 5:
            print(f"  filter {f}: only {len(base)} baseline nights")
            continue
        b = base.flux.median()
        g = g.assign(rel=g.flux / b, sig=(g.flux - b) / g.flux_err)
        rob = 1.4826 * (base.flux / b - 1).abs().median()
        print(f"  filter {f}: baseline {b:.1f} uJy (robust rel. scatter {rob:.3f}), median flux err {g.flux_err.median():.1f} uJy")
        h = g.groupby((g.yr * 2).astype(int) / 2).agg(n=("rel", "size"), rel_med=("rel", "median"), rel_min=("rel", "min"))
        print(h.round(3).to_string())
        faint = g[(g.rel < 0.7) & (g.sig < -5)]
        print(f"  nights with flux < 0.7 x baseline at > 5 sigma: {len(faint)}")
        if len(faint):
            print(faint[["yr", "flux", "flux_err", "rel", "n"]].round(3).to_string(index=False))
    n.to_csv(f"results/atlas_{name}.csv", index=False)
print("DONE")
