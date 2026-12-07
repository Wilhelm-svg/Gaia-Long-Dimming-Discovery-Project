"""Trial #46d: the two-band ZTF period test, validated by injection-recovery in #46c v3 (null false positives
1/101 = 0.01, recovery 0.60 for n > 300; `scratch/blap_inject2band.py`), applied to DR4 BLAP-class sources.
Detection = the highest Lomb-Scargle peaks (10-75 min, 10-day detrending, daily-alias mask) in ZTF g and r,
each band >= 60 epochs, agree within 0.1%. Barycentric times. Controls: SIMBAD BLAPs with Dec > -28.
Output: results/blap_2band.csv. Usage: python src/blap_2band.py
"""
from concurrent.futures import ThreadPoolExecutor

import astropy.units as u
import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord
from astropy.time import Time

from blap_ztf import PALOMAR, detrend, peak
from deep_vet import ztf_lc
from tap import RESULTS, query, save_csv


def one(r):
    try:
        z = ztf_lc(int(r.source_id), r.ra, r.dec)
    except Exception as e:
        return {"source_id": r.source_id, "ztf": f"ERROR {str(e)[:40]}"}
    if len(z) == 0:
        return {"source_id": r.source_id, "ztf": "NO_DATA"}
    z = z.assign(dm=detrend(z))
    t = Time(z.mjd.to_numpy(), format="mjd", scale="utc")
    z["bjd"] = (t.tdb + t.light_travel_time(SkyCoord(r.ra * u.deg, r.dec * u.deg), location=PALOMAR)).mjd
    out = {"source_id": r.source_id, "ztf": "OK", "n_ztf": len(z)}
    for band in ("zg", "zr"):
        b = z[z.filtercode == band]
        out[f"n_{band}"] = len(b)
        if len(b) >= 60:
            p = peak(b.bjd.to_numpy(), b.dm.to_numpy(), b.magerr.to_numpy())
            out[f"f_{band}"], out[f"amp_{band}"] = p["f_ztf"], p["amp_ztf"]
    if "f_zg" in out and "f_zr" in out:
        out["detected"] = abs(out["f_zg"] - out["f_zr"]) < 0.001 * out["f_zr"]
        out["p_min"] = 1440 / out["f_zr"]
    else:
        out["detected"], out["ztf"] = False, "TOO_FEW_PER_BAND"
    return out


def main():
    d = pd.read_csv(RESULTS / "rare_dr4_unique.csv", dtype={"source_id": "int64"})
    cand = d[(d.cls == "BLAP") & d.simbad_id.isna() & (d.dec > -28)].assign(role="candidate")
    c = pd.read_csv(RESULTS / "blap_controls.csv").dropna(subset=["source_id"]).astype({"source_id": "int64"})
    pos = query(f"SELECT source_id, ra, dec FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(map(str, c.source_id))})",
                name="blap46d_ctrl_pos_all")
    ctrl = c.merge(pos, on="source_id")
    ctrl = ctrl[ctrl.dec > -28].assign(role="control")
    t = pd.concat([cand[["source_id", "ra", "dec", "gmag", "frequency", "role"]],
                   ctrl[["source_id", "ra", "dec", "frequency", "role"]].assign(gmag=ctrl.g)], ignore_index=True)
    print(f"{len(cand)} candidates, {len(ctrl)} controls", flush=True)
    with ThreadPoolExecutor(3) as ex:
        res = pd.DataFrame(list(ex.map(one, t.itertuples())))
    r = t.merge(res, on="source_id", how="left")
    save_csv(r, RESULTS / "blap_2band.csv")
    print(r.groupby("role").ztf.value_counts().to_string())
    print(r.groupby("role").detected.sum().to_string())
    pd.set_option("display.width", 220)
    cols = ["source_id", "role", "gmag", "frequency", "n_zg", "n_zr", "f_zg", "f_zr", "p_min", "amp_zr", "detected"]
    print(r[r.ztf == "OK"][cols].round(3).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
