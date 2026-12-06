"""Gaia20dhm colour during the DR4 part of its ingress (2017.75-2020.1): slope of d(BP-RP) vs dG, using
the same rules as alert_census.event_features (S/N > 4, baseline = epochs within 0.15 mag of the bright
20th percentile), plus the ISM expectation for this sightline from GSP-Phot A_BP - A_RP over A_G."""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd

d = pd.read_parquet("data/lc/5923890272191591680.parquet").sort_values("g_obs_time")
d = d[np.isfinite(d.g_mag)]
d["yr"] = 2010.0 + d.g_obs_time / 365.25
base = np.quantile(d.g_mag, 0.2)
c = d[(d.bp_flux_over_error > 4) & (d.rp_flux_over_error > 4) & np.isfinite(d.bp_mag) & np.isfinite(d.rp_mag)].copy()
b = c[c.g_mag < base + 0.15]
c["dG"] = c.g_mag - b.g_mag.median()
c["dBP"], c["dRP"] = c.bp_mag - b.bp_mag.median(), c.rp_mag - b.rp_mag.median()
c["dcol"] = c.dBP - c.dRP
c = c[((c.dRP - c.dG).abs() < 1) & ((c.dBP - c.dG).abs() < 1)]
c["bin"] = (c.yr * 2).round() / 2
print(c.groupby("bin")[["dG", "dBP", "dRP", "dcol"]].median().round(3).assign(n=c.groupby("bin").size()).to_string())
x, y = c.dG.to_numpy(), c.dcol.to_numpy()
sl = np.polyfit(x, y, 1)[0]
rng = np.random.default_rng(1)
bs = [np.polyfit(x[i], y[i], 1)[0] for i in (rng.integers(0, len(x), len(x)) for _ in range(500))]
faint = x > 0.3
print(f"epochs {len(c)}, faint (dG > 0.3) {faint.sum()}, max dG {x.max():.2f}")
print(f"slope d(BP-RP)/dG = {sl:.3f} +- {np.std(bs):.3f}  (grey = 0; ISM dust for this star ~ (A_BP-A_RP)/A_G)")
cen = pd.read_csv("results/alert_census_post.csv")
r = cen[cen.Name == "Gaia20dhm"].iloc[0]
print(f"GSP-Phot A_G {r.ag:.3f}, A_BP {r.abp:.3f}, A_RP {r.arp:.3f} -> ISM slope {(r.abp - r.arp) / r.ag:.3f}")
print(f"ratio dBP/dRP in faint epochs: {np.median(c.dBP[faint]) / np.median(c.dRP[faint]):.2f} (grey 1.0)")
print("DONE")
