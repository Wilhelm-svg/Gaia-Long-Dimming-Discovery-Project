"""Independent test of a Gaia single-dip lead in ASAS-SN V3 data (Principle 5).

Steps (simple, explainable; no fitted model):
 1. ASAS-SN good detections (quality mask 0x617 applied server-side), per band and camera
    (cameras have different zero points), magnitude relative to the camera median.
 2. Dip epochs: > 4 robust sigma fainter, where sigma = 1.4826 x MAD of that camera.
 3. Check whether ASAS-SN observed within +-2 d of the Gaia dip, and what it saw.
 4. Period hint: Box Least Squares (astropy, Kovacs+2002 BLS, the standard transit/eclipse search)
    on the g band over 1-400 d, only reported, not claimed.
Usage: python src/dip_search.py <source_id> <ra> <dec> <gaia_dip_bjd>
"""
import sys

import numpy as np
import pandas as pd

import asassn


def main(sid, ra, dec, t_gaia):
    a = asassn.fetch(int(sid), float(ra), float(dec))
    if not len(a):
        print("no ASAS-SN data")
        return
    a = a.copy()
    a["rel"] = a["mag"] - a.groupby(["band", "camera"])["mag"].transform("median")
    a["sig"] = a.groupby(["band", "camera"])["rel"].transform(lambda s: 1.4826 * np.median(np.abs(s)))
    a["dip"] = a["rel"] > 4 * a["sig"].clip(lower=0.01)
    print(f"{len(a)} detections, bands {a['band'].value_counts().to_dict()}, "
          f"JD range {a['bjd'].min():.1f}-{a['bjd'].max():.1f}")
    print("robust sigma per band:", a.groupby("band")["sig"].median().round(3).to_dict())
    d = a[a["dip"]].sort_values("bjd")
    print(f"\n{len(d)} epochs > 4 sigma faint ({len(d) / len(a):.2%} of all):")
    print(d[["bjd", "band", "camera", "mag", "mag_err", "rel"]].round(3).to_string(index=False)[:4000])
    near = a[np.abs(a["bjd"] - t_gaia) < 2]
    print(f"\nASAS-SN epochs within 2 d of the Gaia dip (BJD {t_gaia:.2f}): {len(near)}")
    if len(near):
        print(near[["bjd", "band", "mag", "rel", "dip"]].round(3).to_string(index=False))
    g = a[a["band"] == "g"]
    if len(g) > 500:
        from astropy.timeseries import BoxLeastSquares
        bls = BoxLeastSquares(g["bjd"].to_numpy(), -g["rel"].to_numpy(), g["mag_err"].to_numpy())
        periods = np.exp(np.linspace(np.log(1.0), np.log(400.0), 20000))
        res = bls.power(periods, [0.05, 0.1, 0.2, 0.4], objective="snr")
        i = int(np.argmax(res.power))
        print(f"\nBLS best: P={res.period[i]:.4f} d, depth={res.depth[i]:.3f} mag, "
              f"duration={res.duration[i]} d, SNR={res.power[i]:.1f}, t0={res.transit_time[i]:.3f}")
        top = np.argsort(res.power)[::-1]
        seen, out = [], []
        for j in top:
            if all(abs(res.period[j] / p - 1) > 0.01 for p in seen):
                seen.append(res.period[j]); out.append((round(res.period[j], 4), round(float(res.power[j]), 1),
                                                        round(float(res.depth[j]), 3)))
            if len(out) == 5:
                break
        print("top 5 distinct BLS peaks (P, SNR, depth):", out)


if __name__ == "__main__":
    main(*sys.argv[1:4], float(sys.argv[4]))
