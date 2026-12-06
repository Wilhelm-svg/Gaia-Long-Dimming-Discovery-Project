"""Independent re-check of the kb/09 claims on Gaia19dpn from raw DR4 epoch photometry and the census row."""
import numpy as np
import pandas as pd

sid = 6099341507268272384
c = pd.read_csv("results/alert_census.csv", dtype={"source_id": "int64"})
r = c[c.source_id == sid].iloc[0]
ebr = (r.abp - r.arp) if np.isfinite(r.abp) else np.nan
print(f"G_base {r.g_base}, BP-RP {r.bp_rp:.3f}, A_G {r.ag:.3f}, E(BP-RP) {ebr:.3f}, (BP-RP)0 {r.bp_rp - ebr:.3f}, M_G {r.abs_g:.2f}")

d = pd.read_parquet(f"data/lc/{sid}.parquet")
d = d[np.isfinite(d.g_mag)].sort_values("g_obs_time").reset_index(drop=True)
d["yr"] = 2010.0 + d.g_obs_time / 365.25
d["g_err"] = 1.0857 / d.g_flux_over_error
base = d[(d.yr < 2018.9) | (d.yr > 2020.2)]
print(f"baseline epochs {len(base)}: G median {base.g_mag.median():.3f}, sd {base.g_mag.std():.3f}, median err {base.g_err.median():.4f}")
# Same-day pairs (consecutive epochs < 0.5 d apart): distribution of |dG| / sqrt(e1^2+e2^2), baseline vs event
d["dt"] = d.g_obs_time.diff()
pairs = d[d.dt < 0.5].copy()
prev = d.shift(1).loc[pairs.index]
pairs["dG"] = pairs.g_mag - prev.g_mag
pairs["dBP"] = pairs.bp_mag - prev.bp_mag
pairs["dRP"] = pairs.rp_mag - prev.rp_mag
pairs["sig"] = pairs.dG.abs() / np.hypot(pairs.g_err, prev.g_err)
pairs["event"] = (pairs.yr > 2018.9) & (pairs.yr < 2020.2)
for ev, g in pairs.groupby("event"):
    print(f"event={ev}: n pairs {len(g)}, median |dG| {g.dG.abs().median():.3f}, max |dG| {g.dG.abs().max():.3f}, "
          f"max sigma {g.sig.max():.1f}, pairs > 5 sigma {(g.sig > 5).sum()}")
pd.set_option("display.width", 200)
print(pairs[pairs.event][["yr", "dt", "g_mag", "dG", "dBP", "dRP", "sig"]].round(3).to_string(index=False))
print("DONE")
