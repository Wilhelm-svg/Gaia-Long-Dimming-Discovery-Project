"""BANYAN Sigma (Gagne+2018, github.com/jgagneastro/banyan_sigma) membership for Gaia19dpn,
run in the isolated venv scratch/_banyan_venv (its pinned numpy/pandas/astropy would break the
project venv). Input: DR4 astrometry from scratch/_dpn_astrom.json (no RV available).
Output: scratch/dpn_banyan.txt"""
import json
import numpy as np
import pandas as pd
from banyan_sigma import membership_probability as banyan_sigma

a = json.load(open("scratch/_dpn_astrom.json"))
out = open("scratch/dpn_banyan.txt", "w", encoding="utf-8")
for lab, plx in (("raw parallax", a["plx"]), ("parallax + 0.049 (minus DR4 tentative_parallax_bias)", a["plx"] + 0.0491)):
    r = banyan_sigma(ra=a["ra"], dec=a["dec"], pmra=a["pmra"], pmdec=a["pmdec"], epmra=a["epmra"],
                     epmdec=a["epmdec"], plx=plx, eplx=a["eplx"])
    out.write(f"=== {lab}: plx {plx:.4f}\n")
    allp = r["ALL"].T
    allp.columns = ["prob"]
    out.write(allp.sort_values("prob", ascending=False).head(8).to_string() + "\n")
    best = r["BEST_HYP"].iloc[0] if "BEST_HYP" in r else r[("BEST_HYP", "Global")].iloc[0]
    out.write(f"BEST_HYP: {best}\n")
    for col in r.columns.get_level_values(0).unique():
        if col.startswith(("UCL", "USCO", "LCC", "UCRA", "LUPUS", "THOR", "BPMG", "ARG", "CAR", "TWA")):
            sub = r[col]
            keep = [c for c in sub.columns if c in ("Prob", "D_OPT", "RV_OPT", "XYZUVW", "D_XYZ", "D_UVW", "UVW_SEP", "XYZ_SEP")]
            out.write(f"  {col}: " + ", ".join(f"{c}={sub[c].iloc[0]:.3g}" for c in keep if np.isscalar(sub[c].iloc[0])) + "\n")
out.close()
