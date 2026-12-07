"""Edge test for the three two-band BLAP detections: search 5-150 /d (periods 10 min - 4.8 h) instead of
19.2-144 /d. A real 73-min pulsation keeps its peak; an edge artefact moves to lower frequency. Also prints
the ESP-HS temperature where DR4 has one, and the top 3 peaks per band."""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from astropy.timeseries import LombScargle
import blap_ztf
from deep_vet import ztf_lc

ap = pd.read_csv("results/ap_check.csv", dtype={"source_id": "int64"})
b = pd.read_csv("results/blap_2band_alias.csv", dtype={"source_id": "int64"})
for sid in (4079483053005841792, 4092410973282106368, 4124383293997895552):
    r = b[b.source_id == sid].iloc[0]
    z = ztf_lc(sid, r.ra, r.dec)
    z = z.assign(dm=blap_ztf.detrend(z))
    a = ap[ap.source_id == sid]
    teff = float(a.teff_esphs.iloc[0]) if len(a) and a.teff_esphs.notna().any() else None
    print(f"\n{sid}: G {r.gmag:.2f}, ESP-HS Teff {teff}, BP-RP {a.bp_rp.iloc[0] if len(a) else 'n/a'}")
    for band in ("zg", "zr"):
        x = z[z.filtercode == band]
        t, y, e = x.mjd.to_numpy(), x.dm.to_numpy(), x.magerr.to_numpy()
        f = np.arange(5.0, 150.0, 1 / (5 * (t.max() - t.min())))
        p = LombScargle(t, y, e).power(f, method="fast", assume_regular_frequency=True)
        p = np.where(blap_ztf.alias_mask(f), p, 0)
        top = []
        for _ in range(3):
            k = int(np.argmax(p))
            top.append((round(f[k], 3), round(1440 / f[k], 1), round(p[k], 3)))
            p[np.abs(f - f[k]) < 0.05] = 0
        print(f"  {band} n={len(x)} top peaks (f /d, P min, power): {top}")
print("DONE")
