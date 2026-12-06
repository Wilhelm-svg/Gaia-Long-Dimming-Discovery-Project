"""Manual look: alert light curve by quarter, DR4 colour, SkyMapper epochs vs Gaia, for two southern leads."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "src")
import alert_lc, skymapper

c = pd.read_csv("results/alert_census.csv", dtype={"source_id": "int64"})
for name in ["Gaia19dpn", "Gaia19bis"]:
    r = c[c.Name == name].iloc[0]
    a = alert_lc.fetch(name)
    a["yr"] = 2010.0 + a.g_obs_time / 365.25
    print(f"===== {name} {r.source_id} G={r.gmag:.2f} plx={r.parallax:.3f}+-{r.parallax / r.plx_snr:.3f} Teff={r.teff:.0f}")
    q = a.groupby((a.yr * 4).astype(int) / 4).g_mag.agg(["size", "median", "min", "max"]).round(2)
    print(q.to_string())
    f = f"data/lc/{r.source_id}.parquet"
    try:
        d = pd.read_parquet(f)
        d = d[np.isfinite(d.g_mag)].sort_values("g_obs_time")
        d["yr"] = 2010.0 + d.g_obs_time / 365.25
        faint = d[d.g_mag > r.g_base + 0.5]
        print("DR4 faint epochs (yr, G, BP, RP, BP-RP):")
        print(faint[["yr", "g_mag", "bp_mag", "rp_mag"]].assign(bprp=faint.bp_mag - faint.rp_mag).round(3).to_string(index=False))
        base = d[d.g_mag < r.g_base + 0.15]
        print(f"baseline BP-RP median {np.nanmedian(base.bp_mag - base.rp_mag):.3f} (n={len(base)})")
    except Exception as e:
        print("no DR4 lc", e)
    sm = skymapper.fetch(r.source_id, r.ra, r.dec)
    t, g = a.g_obs_time.to_numpy(), a.g_mag.to_numpy()
    o = np.argsort(t); t, g = t[o], g[o]
    print("SkyMapper epochs vs bracketing Gaia (t, G):")
    for s in sm.sort_values("mjd").itertuples():
        tt = s.mjd + skymapper.MJD_TO_JD - skymapper.GAIA_T0
        j = np.searchsorted(t, tt)
        lo = f"{tt - t[j-1]:+.0f}d:{g[j-1]:.2f}" if j > 0 else "-"
        hi = f"{t[j] - tt:+.0f}d:{g[j]:.2f}" if j < len(t) else "-"
        print(f"  {2010 + tt / 365.25:.2f} {s.filter} {s.mag_psf:.2f}+-{s.e_mag_psf:.2f}   Gaia before {lo}  after {hi}")
print("DONE")
