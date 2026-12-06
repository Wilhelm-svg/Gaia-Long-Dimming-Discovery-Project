"""Deep vetting of named leads (docs/candidate_checklist.md, checks 1-5). Writes results/vet/<id>.json and prints.

1 catalogues: VSX within 30" (list all), SIMBAD (Harvard mirror) within 10", Gaia DR4 science alerts
2 artefacts : DR4 duplicate/neighbour count within 5" (crowding), IPD multi-peak, RUWE, scan-angle stats
4 independent data: ASAS-SN V3 (cone + light curve), AllWISE colours, NEOWISE W1/W2 epochs
Times: Gaia epoch time = BJD(TCB) - 2455197.5, converted to calendar year for readability.
Usage: python src/vet_one.py <source_id> [<source_id> ...]
"""
import json
import sys

import numpy as np
import pandas as pd
import requests

import asassn
import wise
from tap import DATA, RESULTS, SIMBAD_TAP as _UNUSED, query

SIMBAD = "https://simbad.harvard.edu/simbad/sim-tap/sync"
VSX = "https://vsx.aavso.org/index.php"


def gaia_year(t):
    return 2010.0 + (np.asarray(t, float)) / 365.25  # 2455197.5 = 2010-01-01


def main(ids):
    out_dir = RESULTS / "vet"
    out_dir.mkdir(parents=True, exist_ok=True)
    for sid in ids:
        rep = {"source_id": sid}
        g = query(f"""SELECT g.source_id, g.ra, g.dec, g.l, g.b, g.pmra, g.pmdec, g.parallax, g.parallax_over_error,
                      g.phot_g_mean_mag, g.bp_rp, g.ruwe, g.ipd_frac_multi_peak, g.teff, g.logg, g.distance_gspphot,
                      g.phot_variable_best_class, s.phot_g_scanangle_sig24, s.astro_scanangle_sig35
                      FROM gaiadr4.gaia_source AS g LEFT OUTER JOIN gaiadr4.spurious_signal AS s ON s.source_id=g.source_id
                      WHERE g.source_id = {sid}""", name=f"vet_src_{sid}").iloc[0].to_dict()
        rep["gaia"] = {k: (None if pd.isna(v) else (float(v) if isinstance(v, (int, float, np.floating)) else v))
                       for k, v in g.items()}
        ra, dec = float(g["ra"]), float(g["dec"])
        nb = query(f"""SELECT source_id, phot_g_mean_mag, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{dec}))*3600 AS sep
                      FROM gaiadr4.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{5/3600}))=1""",
                   name=f"vet_nb_{sid}")
        rep["neighbours_within_5arcsec"] = nb[nb["source_id"] != sid][["sep", "phot_g_mean_mag"]].round(2).to_dict("records")
        al = query(f"SELECT name FROM gaiadr4.science_alerts WHERE source_id = {sid}", name=f"vet_alert_{sid}")
        rep["gaia_alerts"] = al["name"].tolist() if len(al) else []
        try:
            v = requests.get(VSX, timeout=60, params={"view": "api.list", "ra": ra, "dec": dec, "radius": 30 / 3600,
                                                      "format": "json"}).json()
            objs = (v.get("VSXObjects") or {}).get("VSXObject") or []
            rep["vsx_within_30arcsec"] = [{k: o.get(k) for k in ("Name", "VariabilityType", "RA2000", "Declination2000",
                                                                  "MaxMag", "MinMag")} for o in objs]
        except Exception as e:
            rep["vsx_error"] = str(e)[:120]
        try:
            q = (f"SELECT main_id, otype, nbref, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{dec}))*3600 AS sep "
                 f"FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{10/3600}))=1 ORDER BY sep")
            s = requests.get(SIMBAD, timeout=45, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json",
                                                         "QUERY": q}).json()
            rep["simbad_within_10arcsec"] = s.get("data")
        except Exception as e:
            rep["simbad_error"] = str(e)[:120]
        try:
            aw = wise.allwise(sid, ra, dec)
            rep["allwise"] = {k: aw.get(k) for k in ("w1mpro", "w2mpro", "w3mpro", "w4mpro", "w3snr", "w4snr")}
            nw = wise.neowise(sid, ra, dec)
            nw = nw[nw["qual_frame"] > 0] if len(nw) else nw
            if len(nw):
                yr = (nw["mjd"] - 51544.0) / 365.25 + 2000
                rep["neowise_w1_median_by_year"] = nw.groupby(np.floor(yr))["w1mpro"].median().round(2).to_dict()
        except Exception as e:
            rep["wise_error"] = str(e)[:120]
        try:
            a = asassn.fetch(sid, ra, dec, float(g["pmra"] or np.nan), float(g["pmdec"] or np.nan))
            rep["asassn_detections"] = len(a)
            if len(a):
                yr = (a["bjd"] - 2451544.5) / 365.25 + 2000
                rep["asassn_median_by_year_band"] = {b: a[a["band"] == b].groupby(np.floor(yr[a["band"] == b]))["mag"]
                                                     .median().round(2).to_dict() for b in a["band"].unique()}
        except Exception as e:
            rep["asassn_error"] = str(e)[:120]
        f = DATA / "lc" / f"{sid}.parquet"
        if f.exists():
            lc = pd.read_parquet(f)
            ok = lc["g_mag"].notna()
            rep["gaia_lc_G_median_by_year"] = lc[ok].groupby(np.floor(gaia_year(lc.loc[ok, "g_obs_time"])))["g_mag"] \
                .median().round(2).to_dict()
        (out_dir / f"{sid}.json").write_text(json.dumps(rep, indent=1, default=str))
        print(json.dumps(rep, indent=1, default=str), flush=True)


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]])
