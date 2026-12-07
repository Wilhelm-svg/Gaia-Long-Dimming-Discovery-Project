"""Trial #48 vetting of rare-class DR4 sources not in SIMBAD (results/rare_dr4_unique.csv).

1. Novelty beyond SIMBAD: every VizieR table within 3" (astroquery); a table whose name or description
   mentions the class (RCB: "R CrB|RCB|hydrogen-deficient"; SDB: "subdwarf|sdB|hot sub"; BLAP: "BLAP|blue
   large") means the object is already catalogued as such.
2. GALEX UV (GUVcat, II/335) where present: NUV - G. Copied from the composite-sdB literature (e.g. Vos+2018),
   where an FGK star with a hot companion shows a UV excess that a single FGK star cannot have.
3. Luminosity where parallax S/N > 5 (no extinction correction): RCB stars are supergiants (M_V ~ -5 to -3), so
   M_G > 0 argues against RCB.
Output: results/rare_vet.csv. Usage: python src/rare_vet.py [classes, default RCB,SDB,BLAP]
"""
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import astropy.units as u
import numpy as np
import pandas as pd
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier

from tap import RESULTS, save_csv

KEYS = {"RCB": r"R ?CrB|RCB|hydrogen.deficient|R Coronae", "SDB": r"subdwarf|\bsd[BO]\b|hot sub", "BLAP": r"BLAP|blue large"}


def one(r):
    v = Vizier(columns=["*"], row_limit=3, timeout=120)
    try:
        res = v.query_region(SkyCoord(r.ra * u.deg, r.dec * u.deg), radius=3 * u.arcsec)
    except Exception as e:
        return {"source_id": r.source_id, "viz_error": str(e)[:60]}
    pat = re.compile(KEYS[r.cls], re.I)
    names = list(res.keys())
    cls_tabs = [k for k in names if pat.search(k + " " + str(res[k].meta.get("description", "")))]
    out = {"source_id": r.source_id, "n_viz_tables": len(names), "class_tables": " | ".join(
        f"{k}: {str(res[k].meta.get('description', ''))[:50]}" for k in cls_tabs), "n_class_tables": len(cls_tabs)}
    g = [k for k in names if k.startswith("II/335")]
    if g:
        t = res[g[0]]
        for col in ("NUVmag", "FUVmag"):
            if col in t.colnames:
                out[col.lower()] = float(np.ma.filled(t[col][0], np.nan))
    return out


def main(classes=("RCB", "SDB", "BLAP")):
    d = pd.read_csv(RESULTS / "rare_dr4_unique.csv", dtype={"source_id": "int64"})
    t = d[d.simbad_id.isna() & d.cls.isin(classes)]
    print(f"{len(t)} not-in-SIMBAD sources: {t.cls.value_counts().to_dict()}", flush=True)
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(one, t.itertuples()))
    r = t.merge(pd.DataFrame(rows), on="source_id", how="left")
    r["abs_g"] = np.where(r.plx_snr > 5, r.gmag + 5 * np.log10(r.parallax.clip(lower=1e-3) / 100), np.nan)
    if "nuvmag" in r:
        r["nuv_g"] = r.nuvmag - r.gmag
    save_csv(r, RESULTS / "rare_vet.csv")
    print("errors:", int(r.viz_error.notna().sum()) if "viz_error" in r else 0)
    for c in classes:
        s = r[r.cls == c]
        print(f"\n{c}: {len(s)}; already in a class-specific VizieR table: {int((s.n_class_tables > 0).sum())}; "
              f"with GALEX NUV: {int(s.nuvmag.notna().sum()) if 'nuvmag' in s else 0}")
    pd.set_option("display.width", 250, "display.max_colwidth", 90)
    cols = [c for c in ["source_id", "cls", "p_class", "gmag", "bp_rp", "abs_g", "b", "nuv_g", "n_class_tables", "class_tables"] if c in r]
    print(r[r.cls == "RCB"][cols].round(2).to_string(index=False))
    print(r[r.cls == "BLAP"][cols].round(2).sort_values("p_class", ascending=False).head(30).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else ("RCB", "SDB", "BLAP"))
