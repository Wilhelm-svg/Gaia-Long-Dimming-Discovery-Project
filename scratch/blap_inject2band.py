"""#46c v3: two-band agreement as the detection rule (copied practice: a real pulsation shows the same
period in independent filters, while noise and sampling peaks land at unrelated frequencies).
Same 120 real ZTF light curves and injections as v2 (seeded identically). A detection = the highest peaks
in zg and zr (each >= 60 epochs) agree within 0.1%. Pass rule (as in #46c): null false positives <= 0.05 and
recovery >= 0.6 for light curves with n > 300."""
import glob
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from blap_ztf import detrend, peak

rng = np.random.default_rng(20261207)
rows = []
for f in sorted(glob.glob("data/ztf/*.csv")):
    try:
        z = pd.read_csv(f)
    except Exception:
        continue
    if "catflags" in z:
        z = z[z.catflags == 0]
    if len(z) < 150:
        continue
    dm = detrend(z)
    if np.nanstd(dm) > 0.3:
        continue
    z = z.assign(dm=dm)
    P = rng.uniform(15, 70) / 1440
    A = rng.uniform(0.15, 0.35)
    ph0 = rng.uniform()
    res = {"n": len(z), "inj_f": 1 / P}
    for band in ("zg", "zr"):
        b = z[z.filtercode == band]
        if len(b) < 60:
            res[band] = None
            continue
        t, y, e = b.mjd.to_numpy(), b.dm.to_numpy(), b.magerr.to_numpy()
        ph = ((t / P) + ph0) % 1
        saw = np.where(ph < 0.2, -A * ph / 0.2, -A + A * (ph - 0.2) / 0.8)
        res[f"null_{band}"] = peak(t, y, e)["f_ztf"]
        res[f"inj_{band}"] = peak(t, y + saw - saw.mean(), e)["f_ztf"]
    rows.append(res)
    if len(rows) % 20 == 0:
        print(f"  {len(rows)} done", flush=True)
    if len(rows) >= 120:
        break
r = pd.DataFrame(rows)
both = r.null_zg.notna() & r.null_zr.notna()
agree = lambda a, b: (a - b).abs() < 0.001 * b  # noqa: E731
r["null_det"] = both & agree(r.null_zg, r.null_zr)
r["inj_det"] = both & agree(r.inj_zg, r.inj_zr) & agree(r.inj_zg, r.inj_f)
r.to_csv("results/blap_inject_2band.csv", index=False)
print(f"{len(r)} light curves; both bands >= 60 epochs: {int(both.sum())}")
print(f"null false positives: {r.null_det[both].mean():.3f} ({int(r.null_det.sum())}/{int(both.sum())})")
print(f"recovery (both bands): {r.inj_det[both].mean():.2f}; n > 300: {r.inj_det[both & (r.n > 300)].mean():.2f}")
ok = r.null_det[both].mean() <= 0.05 and r.inj_det[both & (r.n > 300)].mean() >= 0.6
print("PASS" if ok else "FAIL")
print("DONE")
