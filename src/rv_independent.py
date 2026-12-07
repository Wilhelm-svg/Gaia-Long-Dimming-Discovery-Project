"""Trial #44e step 2: novelty and independent checks for the RV orbit candidates (results/rv_candidates.csv).
  - Gaia DR3 non-single-star orbit (gaiadr3.nss_two_body_orbit, ARI): already solved in DR3 means known.
  - VizieR within 3": any catalogue whose title or name mentions binary/spectroscopic/radial velocity/APOGEE/
    LAMOST/RAVE/GALAH, so a published multi-epoch RV (independent spectrograph) can be found.
Output: results/rv_candidates_checked.csv. Usage: python src/rv_independent.py
"""
import re

import pandas as pd
from astroquery.vizier import Vizier
import astropy.units as u
from astropy.coordinates import SkyCoord

from tap import RESULTS, query, save_csv

KEY = re.compile(r"binar|spectroscopic|radial|APOGEE|LAMOST|RAVE|GALAH|SB9|orbit", re.I)


def main():
    c = pd.read_csv(RESULTS / "rv_candidates.csv", dtype={"source_id": "int64"})
    ids = ",".join(str(s) for s in c.source_id)
    n3 = query(f"SELECT source_id, nss_solution_type, period, eccentricity, semi_amplitude_primary FROM gaiadr3.nss_two_body_orbit "
               f"WHERE source_id IN ({ids})", name="rv44e_dr3nss") if len(c) else pd.DataFrame()
    print(f"DR3 NSS orbits among {len(c)}: {len(n3)}")
    if len(n3):
        print(n3.to_string(index=False))
    v = Vizier(columns=["*"], row_limit=5)
    rows = []
    for r in c.itertuples():
        try:
            res = v.query_region(SkyCoord(r.ra * u.deg, r.dec * u.deg), radius=3 * u.arcsec)
            hits = [k for k in res.keys() if KEY.search(k + " " + str(res[k].meta.get("description", "")))]
            desc = [f"{k}: {str(res[k].meta.get('description', ''))[:60]}" for k in hits]
        except Exception as e:
            hits, desc = [], [f"ERROR {str(e)[:50]}"]
        rows.append({"source_id": r.source_id, "n_vizier_rv_tables": len(hits), "vizier_rv_tables": " | ".join(desc)})
    c = c.merge(pd.DataFrame(rows), on="source_id")
    c["dr3_nss"] = c.source_id.isin(set(n3.source_id) if len(n3) else set())
    save_csv(c, RESULTS / "rv_candidates_checked.csv")
    pd.set_option("display.width", 250, "display.max_colwidth", 200)
    print(c[["source_id", "gmag", "period_d", "K", "f_m", "status", "simbad_id", "dr3_nss", "n_vizier_rv_tables"]].to_string(index=False))
    for r in c[c.n_vizier_rv_tables > 0].itertuples():
        print(f"{r.source_id}: {r.vizier_rv_tables}")
    print("DONE")


if __name__ == "__main__":
    main()
