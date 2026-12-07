"""Trial #46b step 3: independent periods for DR4 BLAP-class sources from ZTF (IRSA light-curve API).

Per star: ZTF g and r with catflags == 0, each filter/field/CCD offset to its own median, times corrected
to the solar-system barycentre (light travel time is +-8 min over a year, a quarter of a BLAP cycle),
Lomb-Scargle over 10-75 min periods (19.2-144 /d).
Validation first (--controls): SIMBAD BLAPs with Dec > -28 whose Gaia short-timescale frequency is above
25 /d (taken as the reference); the ZTF period must match within 2% (or a +-1, +-2 /d alias).
Output: results/blap_ztf.csv or results/blap_ztf_controls.csv. Usage: python src/blap_ztf.py [--controls] [N]
"""
import sys
from concurrent.futures import ThreadPoolExecutor

import astropy.units as u
import numpy as np
import pandas as pd
from astropy.coordinates import EarthLocation, SkyCoord
from astropy.time import Time
from astropy.timeseries import LombScargle

from deep_vet import ztf_lc
from tap import RESULTS, query, save_csv

PALOMAR = EarthLocation(lat=33.3563 * u.deg, lon=-116.8650 * u.deg, height=1712 * u.m)
FMIN, FMAX = 1440 / 75, 1440 / 10  # cycles per day


def period(sid, ra, dec):
    try:
        z = ztf_lc(sid, ra, dec)
    except Exception as e:
        return {"source_id": sid, "ztf": f"ERROR {str(e)[:40]}"}
    if len(z) < 80:
        return {"source_id": sid, "ztf": "TOO_FEW", "n_ztf": len(z)}
    z = z.copy()
    t = Time(z.mjd.to_numpy(), format="mjd", scale="utc")
    bjd = (t.tdb + t.light_travel_time(SkyCoord(ra * u.deg, dec * u.deg), location=PALOMAR)).mjd
    return {"source_id": sid, "ztf": "OK", "n_ztf": len(z), **peak(bjd, detrend(z), z.magerr.to_numpy())}


def detrend(z):
    """Magnitude offsets from the median of each filter/field/CCD and 10-day bin. #46c: with whole-season
    medians, slow variability leaked into the 10-75 min window and 37% of non-BLAP light curves gave a
    'significant' peak; 10-day bins remove trends but keep a < 75-min signal (hundreds of cycles per bin)."""
    keys = [k for k in ("filtercode", "field", "ccdid") if k in z]
    b = (z.mjd // 10).astype(int).rename("bin10")
    return (z.mag - z.groupby(keys + [b]).mag.transform("median")).to_numpy()


def alias_mask(f, width=0.05):
    """True away from integer multiples of the solar and sidereal day (#46c null peaks sat at 46, 47, 48,
    49 and 96 /d: a ground survey's daily sampling folds slow signals there)."""
    return (np.abs(f - np.round(f)) > width) & (np.abs(f / 1.0027379 - np.round(f / 1.0027379)) > width)


def peak(t, dm, err):
    """Highest Lomb-Scargle peak in 10-75 min periods away from daily aliases: frequency, power, Baluev
    FAP (uncalibrated: see #46c), model amplitude."""
    f = np.arange(FMIN, FMAX, 1 / (5 * (t.max() - t.min())))
    ls = LombScargle(t, dm, err)
    p = ls.power(f, method="fast", assume_regular_frequency=True)  # np.arange grid is regular
    p = np.where(alias_mask(f), p, 0.0)
    k = int(np.argmax(p))
    fap = float(ls.false_alarm_probability(p[k], minimum_frequency=FMIN, maximum_frequency=FMAX))
    y = ls.model(t, f[k])
    return {"f_ztf": float(f[k]), "p_ztf_min": 1440 / f[k], "power": float(p[k]), "fap": fap,
            "amp_ztf": float(y.max() - y.min())}


def match(f_ztf, f_ref):
    return any(abs(f_ztf - (f_ref + a)) < 0.02 * f_ref for a in (0, 1, -1, 2, -2))


def main(controls=False, n=200):
    if controls:
        c = pd.read_csv(RESULTS / "blap_controls.csv")
        c = c[c.frequency > 25].astype({"source_id": "int64"})
        pos = query(f"SELECT source_id, ra, dec FROM gaiadr4.gaia_source WHERE source_id IN "
                    f"({','.join(str(s) for s in c.source_id)})", name="blap46b_ctrl_pos")
        t = c.merge(pos, on="source_id")
        t = t[t.dec > -28].head(n)
    else:
        d = pd.read_csv(RESULTS / "blap_dr4.csv", dtype={"source_id": "int64"})
        t = d[d.simbad_id.isna() & (d.dec > -28)].sort_values("gmag").head(n)
    print(f"{len(t)} stars", flush=True)
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(lambda r: period(int(r.source_id), r.ra, r.dec), t.itertuples()))
    r = t.merge(pd.DataFrame(rows), on="source_id", how="left")
    ok = r.ztf == "OK"
    r["sts_match"] = [match(a, b) if o and b == b and b > 0 else None for a, b, o in zip(r.f_ztf, r.frequency, ok)]
    r["confirmed"] = ok & ((r.sts_match == True) | (r.frequency.isna() & (r.fap < 1e-4)))  # noqa: E712
    save_csv(r, RESULTS / ("blap_ztf_controls.csv" if controls else "blap_ztf.csv"))
    print(r.ztf.value_counts().to_dict())
    cols = ["source_id", "gmag", "frequency", "f_ztf", "p_ztf_min", "power", "fap", "amp_ztf", "n_ztf", "sts_match", "confirmed"]
    pd.set_option("display.width", 250)
    print(r[[c for c in cols if c in r]].round(4).to_string(index=False))
    print(f"confirmed {int(r.confirmed.sum())} of {int(ok.sum())} with ZTF data")
    print("DONE")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--controls"]
    main("--controls" in sys.argv, int(a[0]) if a else 200)
