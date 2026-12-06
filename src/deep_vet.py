"""Deep vetting for leads that survived vet_chain.py (playbook from lead 423817344029845632).

Per source:
 1. VizieR all-catalogue cone (Harvard mirror), 3": lists every published table containing the
    source. This is what caught Lata+2021 when VSX/ASAS-SN/SIMBAD-TAP missed it.
 2. ZTF light curve (IRSA API, slow: up to ~2 min each), catflags == 0 only:
    per-band stats, faint-state fraction, same-night g/r colour slope dg/dr during dimming
    (about 1.2-1.5 suggests dust reddening, about 1 grey occultation), plot results/deep/<id>.png.
Output: results/deep/<id>.json
Usage: python src/deep_vet.py <source_id> <ra> <dec> [more triplets]
"""
import io
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier

from tap import DATA, RESULTS

ZTF_API = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"
OUT = RESULTS / "deep"
# Large surveys that list nearly every star; their presence says nothing about novelty.
SURVEYS = ("I/345", "I/350", "I/355", "I/357", "I/358", "I/360", "II/246", "II/328", "II/349", "II/363",
           "II/311", "I/322", "I/337", "I/339", "I/347", "I/348", "II/336", "II/335", "IV/38", "IV/39",
           "I/352", "II/379", "II/312", "II/365", "II/358", "I/353", "I/354", "I/356", "IV/40", "J/AJ/156/58",
           "V/154", "II/367", "II/368", "II/373", "I/340", "I/359", "I/361")


def vizier_tables(ra, dec, radius=3):
    v = Vizier(row_limit=3, timeout=180, vizier_server="vizier.cfa.harvard.edu")
    res = v.query_region(SkyCoord(ra, dec, unit="deg"), radius=radius * u.arcsec)
    out = []
    for k in res.keys():
        out.append({"table": k, "n": len(res[k]), "desc": str(res[k].meta.get("description", ""))[:90],
                    "survey": k.startswith(SURVEYS)})
    return out


def ztf_lc(sid, ra, dec):
    f = DATA / "ztf" / f"{int(sid)}.csv"
    f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists():
        r = requests.get(ZTF_API, timeout=400, params={"POS": f"CIRCLE {ra} {dec} {1.5/3600}", "FORMAT": "csv"})
        r.raise_for_status()
        f.write_text(r.text)
    df = pd.read_csv(f)
    return df[df.catflags == 0] if "catflags" in df else df


def lc_summary(df):
    rep = {}
    for b, g in df.groupby("filtercode"):
        rep[b] = {"n": len(g), "median": round(g.mag.median(), 2), "p95": round(g.mag.quantile(.95), 2),
                  "max": round(g.mag.max(), 2), "err": round(g.magerr.median(), 3),
                  "mjd": [int(g.mjd.min()), int(g.mjd.max())],
                  "faint_frac_0.5": round(float((g.mag > g.mag.median() + 0.5).mean()), 3)}
    zg = df[df.filtercode == "zg"].assign(night=lambda d: d.mjd.round())
    zr = df[df.filtercode == "zr"].assign(night=lambda d: d.mjd.round())
    p = zg.groupby("night").mag.median().to_frame("g").join(zr.groupby("night").mag.median().to_frame("r"), how="inner")
    if len(p) > 10:
        p["dr"], p["dg"] = p.r - p.r.median(), p.g - p.g.median()
        deep = p[p.dr > 0.2]
        rep["paired_nights"] = len(p)
        rep["n_paired_dim_nights"] = len(deep)
        if len(deep) >= 3:
            rep["dg_dr_slope_dim"] = round(float(np.polyfit(p.dr, p.dg, 1)[0]), 2)
    return rep, p


def plot(sid, df, p):
    fig, ax = plt.subplots(2, 1, figsize=(11, 7))
    for b, c in (("zg", "g"), ("zr", "r"), ("zi", "k")):
        g = df[df.filtercode == b]
        ax[0].plot(g.mjd, g.mag, ".", c=c, ms=3, label=b)
    ax[0].invert_yaxis(); ax[0].legend(); ax[0].set_title(f"ZTF {sid}")
    if len(p) > 10:
        ax[1].plot(p.dr, p.g - p.r, "o", ms=3); ax[1].set_xlabel("r - median r"); ax[1].set_ylabel("g - r")
    fig.savefig(OUT / f"{sid}.png", dpi=90)
    plt.close(fig)


def main(args):
    OUT.mkdir(parents=True, exist_ok=True)
    for i in range(0, len(args), 3):
        sid, ra, dec = int(args[i]), float(args[i + 1]), float(args[i + 2])
        rep = {"source_id": sid, "ra": ra, "dec": dec}
        try:
            t = vizier_tables(ra, dec)
            rep["vizier_nonsurvey"] = [x for x in t if not x["survey"]]
            rep["vizier_n_tables"] = len(t)
        except Exception as e:
            rep["vizier_error"] = str(e)[:120]
        if dec > -30:
            try:
                df = ztf_lc(sid, ra, dec)
                rep["ztf"], p = lc_summary(df)
                plot(sid, df, p)
            except Exception as e:
                rep["ztf_error"] = str(e)[:120]
        (OUT / f"{sid}.json").write_text(json.dumps(rep, indent=1, default=str))
        print(json.dumps(rep, indent=1, default=str), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
    print("DONE")
