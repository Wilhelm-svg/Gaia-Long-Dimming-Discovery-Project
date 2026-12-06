"""Cross-survey verification that works for faint and crowded sources (the bottleneck).

Sources, all reachable from here and tested (2026-12-06):
 - ZTF DR24 object statistics via IRSA TAP (ztf_objects_dr24): per-filter summary stats
   (nobs, medianmag, magrms, medmagerr, minmag, maxmag, skewness, n points 3/5 sigma below mean,
   consecutive faint runs). ZTF pixel 1.0", seeing ~2"; depth r ~ 20.5; 2018 onwards; dec > -30.
   Tabular and fast (the light-curve API was too slow).
 - Pan-STARRS1 DR2 detections via MAST catalog API: multi-epoch PSF fluxes 2010-2014 (before Gaia),
   1" resolution, depth ~22. Gives a pre-Gaia baseline.
 - AllWISE / NEOWISE (IRSA TAP), ASAS-SN V3 (bright sources).
Verdict rules (simple, explainable):
 ZTF variable   : magrms > 3 x medmagerr in a band with nobs >= 50
 ZTF dips       : nbelowmeanbystd_3 >= 3 (in magnitudes, 'below mean' = brighter; we use 'above mean' = fainter)
 PS1 baseline   : median and spread of PSF mags per filter
Usage: python src/xverify.py <source_id> <ra> <dec> [more triplets ...]
"""
import io
import json
import sys

import numpy as np
import pandas as pd
import requests

from tap import RESULTS, query

IRSA = "https://irsa.ipac.caltech.edu/TAP"
PS1 = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv"
PS1_FILTERS = {1: "g", 2: "r", 3: "i", 4: "z", 5: "y"}


def ztf_stats(sid, ra, dec, radius=1.5):
    # NB: IRSA's Oracle backend rejects DISTANCE()*3600 arithmetic here (ORA-01722); compute separation in Python.
    q = (f"SELECT oid, ra, dec, filtercode, nobs, ngoodobs, medianmag, magrms, medmagerr, minmag, maxmag, skewness, "
         f"nabovemeanbystd_3, nabovemeanbystd_5, nconsecabovemeanbystd_3, vonneumannratio, refchi, refsharp "
         f"FROM ztf_objects_dr24 WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{radius/3600}))=1")
    r = requests.get(f"{IRSA}/sync", timeout=180, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q})
    r.raise_for_status()
    d = pd.read_csv(io.StringIO(r.text))
    if "filtercode" not in d:
        return {"ztf_error": r.text[:300]}
    d["sep"] = np.hypot((d["ra"] - ra) * np.cos(np.radians(dec)), d["dec"] - dec) * 3600
    if not len(d):
        return {"ztf": "no ZTF object within 1.5 arcsec"}
    out = {}
    for fc, g in d.groupby("filtercode"):
        r = g.sort_values("nobs", ascending=False).iloc[0]  # one object per filter (most epochs)
        var = bool(r["nobs"] >= 50 and r["magrms"] > 3 * r["medmagerr"])
        out[fc] = {"nobs": int(r["nobs"]), "median": round(float(r["medianmag"]), 3),
                   "rms": round(float(r["magrms"]), 3), "err": round(float(r["medmagerr"]), 3),
                   "min": round(float(r["minmag"]), 2), "max": round(float(r["maxmag"]), 2),
                   "skew": round(float(r["skewness"]), 2), "n_faint_3sig": int(r["nabovemeanbystd_3"]),
                   "n_faint_5sig": int(r["nabovemeanbystd_5"]), "consec_faint_3sig": int(r["nconsecabovemeanbystd_3"]),
                   "sep": round(float(r["sep"]), 2), "variable": var}
    return {"ztf": out}


def ps1(sid, ra, dec, radius=1.0):
    r = requests.get(PS1, timeout=60, params={"ra": ra, "dec": dec, "radius": radius / 3600,
                                              "columns": "[obsTime,filterID,psfFlux,psfFluxErr,psfQfPerfect]"})
    r.raise_for_status()
    d = pd.read_csv(io.StringIO(r.text))
    d = d[(d["psfFlux"] > 0) & (d["psfQfPerfect"] > 0.9)]
    if not len(d):
        return {"ps1": "no good PS1 detections"}
    d["mag"] = -2.5 * np.log10(d["psfFlux"]) + 8.90  # PS1 fluxes are in Jy -> AB mag
    out = {}
    for fid, g in d.groupby("filterID"):
        out[PS1_FILTERS.get(int(fid), str(fid))] = {"n": len(g), "median": round(float(g["mag"].median()), 3),
                                                    "range": round(float(g["mag"].max() - g["mag"].min()), 3),
                                                    "mjd_span": [round(float(g["obsTime"].min()), 1),
                                                                 round(float(g["obsTime"].max()), 1)]}
    return {"ps1": out}


def main(args):
    out_dir = RESULTS / "xverify"
    out_dir.mkdir(parents=True, exist_ok=True)
    for i in range(0, len(args), 3):
        sid, ra, dec = int(args[i]), float(args[i + 1]), float(args[i + 2])
        rep = {"source_id": sid}
        for fn in (ztf_stats, ps1):
            try:
                rep.update(fn(sid, ra, dec))
            except Exception as e:
                rep[fn.__name__ + "_error"] = str(e)[:150]
        (out_dir / f"{sid}.json").write_text(json.dumps(rep, indent=1))
        print(json.dumps(rep, indent=1), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
