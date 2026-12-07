"""#46c: injection-recovery test of the ZTF period search in src/blap_ztf.py (the known-BLAP control
check failed for lack of data: 11 IRSA errors, 5 with too few epochs, 2 usable).
Real ZTF light curves already cached in data/ztf (stars from the dimming work, 13-19 mag) are used as
noise and cadence: (a) null run on the data as they are, (b) the same data plus a BLAP-like sawtooth
(rise in 20% of the cycle), period 15-70 min, peak-to-peak 0.15-0.35 mag, random phase.
Recovered = peak frequency within 0.5% of the injected one. Reports recovery, and the null peaks'
power/FAP and frequency distribution, so a detection threshold can be set from evidence."""
import glob
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from blap_ztf import FMIN, detrend, peak

rng = np.random.default_rng(20261207)
rows = []
files = sorted(glob.glob("data/ztf/*.csv"))
for f in files:
    try:
        z = pd.read_csv(f)
    except Exception:
        continue
    if "catflags" in z:
        z = z[z.catflags == 0]
    if len(z) < 150:
        continue
    t, dm, e = z.mjd.to_numpy(), detrend(z), z.magerr.to_numpy()
    if np.nanstd(dm) > 0.3:  # strongly variable stars (deep dimmers) would dominate the null; skip
        continue
    null = peak(t, dm, e)
    P = rng.uniform(15, 70) / 1440
    A = rng.uniform(0.15, 0.35)
    ph = ((t / P) + rng.uniform()) % 1
    saw = np.where(ph < 0.2, -A * ph / 0.2, -A + A * (ph - 0.2) / 0.8)  # brighten fast, fade slowly
    inj = peak(t, dm + saw - saw.mean(), e)
    rows.append({"file": f.split("\\")[-1].split("/")[-1], "n": len(z), "sd": float(np.nanstd(dm)),
                 "null_f": null["f_ztf"], "null_power": null["power"], "null_fap": null["fap"],
                 "inj_f": 1 / P, "inj_amp": A, "rec_f": inj["f_ztf"], "rec_power": inj["power"], "rec_fap": inj["fap"]})
    if len(rows) % 10 == 0:
        print(f"  {len(rows)} done", flush=True)
    if len(rows) >= 120:
        break
r = pd.DataFrame(rows)
r["recovered"] = (r.rec_f - r.inj_f).abs() < 0.005 * r.inj_f
r.to_csv("results/blap_inject.csv", index=False)
print(f"{len(r)} light curves (n >= 150, sd <= 0.3 mag)")
print(f"recovered {r.recovered.mean():.2f}; by n: {r.groupby(pd.cut(r.n, [150, 300, 600, 3000])).recovered.mean().round(2).to_dict()}")
print("null power quantiles:", r.null_power.quantile([.5, .9, .99, 1]).round(3).to_dict())
print("null FAP quantiles:", r.null_fap.quantile([0, .01, .05, .1, .5]).to_dict())
print("recovered power quantiles:", r[r.recovered].rec_power.quantile([0, .1, .5]).round(3).to_dict())
for thr in (1e-4, 1e-6, 1e-10):
    print(f"FAP < {thr:g}: null false positives {(r.null_fap < thr).mean():.3f}, injected kept and recovered {(r.recovered & (r.rec_fap < thr)).mean():.2f}")
print("null peak frequency within 1.5 /d of the lower bound:", ((r.null_f - FMIN) < 1.5).mean().round(3))
print("null peak frequencies:", np.round(np.sort(r.null_f.to_numpy())[:: max(1, len(r) // 20)], 2).tolist())
print("DONE")
