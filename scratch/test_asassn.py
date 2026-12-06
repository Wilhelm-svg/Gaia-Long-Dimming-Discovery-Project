"""Ground-truth test for the verification tools (must pass before verify.py is trusted).
Gaia17bpp: G 16.5 -> ~20.5 dimming 2014-2017, then recovery (Tzanidakis+2023); ASAS-SN g limit ~18.5,
so we expect detections mainly after recovery, plus non-detections or faint points during the dip.
ASASSN-21qj (V~13.5): dimming episode starting late 2021, so we expect a clear brightness drop after ~JD 2459500."""
import sys, time
sys.path.insert(0, "src")
import numpy as np
import asassn, wise

for name, sid, ra, dec in [("Gaia17bpp", -17, 294.3465, 17.98414), ("ASASSN-21qj", -21, 123.8475, -38.989806)]:
    t = time.time()
    try:
        a = asassn.fetch(sid, ra, dec)
        print(f"{name}: ASAS-SN {len(a)} good detections ({time.time()-t:.0f}s)")
        if len(a):
            for band in ("V", "g"):
                s = a[a["band"] == band]
                if len(s):
                    yrs = (s["bjd"] - 2451544.5) / 365.25 + 2000
                    by_year = s.groupby(np.floor(yrs))["mag"].median().round(2).to_dict()
                    print(f"  {band}: median mag by year {by_year}")
    except Exception as e:
        print(name, "ASAS-SN ERROR", repr(e)[:300])
    try:
        aw = wise.allwise(sid, ra, dec)
        nw = wise.neowise(sid, ra, dec)
        print(f"  AllWISE W1-W2={aw.get('w1mpro', np.nan) - aw.get('w2mpro', np.nan):.2f}; NEOWISE rows {len(nw)}")
    except Exception as e:
        print(name, "WISE ERROR", repr(e)[:300])
