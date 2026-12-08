"""SIMBAD (IDIA mirror) cross-match of every census alert: nearest object within 3" at the Gaia
position, its type and reference count, and whether SIMBAD already knows the alert itself.

One TAP upload-free query per batch: an OR of CONTAINS circles (as in alert_census.match_dr4).
Output: results/alert_census[_post]_simbad.csv. Usage: python src/census_simbad.py [dr4|post]
"""
import sys

import numpy as np
import pandas as pd

from novelty import simbad_tap
from tap import RESULTS

R = 3.0  # arcsec; DR4 epoch 2016-ish positions vs SIMBAD J2000 (high-pm stars are rare among faders)
VAR_TYPES = {"V*", "Ir*", "Er*", "Ro*", "Pu*", "LP*", "Mi*", "RR*", "Ce*", "cC*", "dS*", "EB*", "El*", "Or*",
             "TT*", "Y*O", "Ae*", "BY*", "RS*", "CV*", "No*", "Fl*", "RC*", "sr*", "Be*", "Sy*", "XB*", "PN", "ev",
             "YSO", "LP?", "Y*?", "CV?", "RC?", "Sy?", "EB?", "TT?", "Ae?", "V*?"}


def main(scope="dr4"):
    sfx = "" if scope == "dr4" else f"_{scope}"
    c = pd.read_csv(RESULTS / f"alert_census{sfx}.csv", dtype={"source_id": "int64"})
    # SIMBAD is epoch J2000, DR4 J2017.5: move positions back first (red-dwarf scopes are nearby, high-pm stars)
    from sts_channel import _to_j2000
    c = c.drop(columns=["ra", "dec"]).merge(_to_j2000(c[["source_id", "ra", "dec"]].drop_duplicates("source_id")), on="source_id")
    rows = []
    for i in range(0, len(c), 40):
        b = c.iloc[i:i + 40]
        circ = " OR ".join(f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {R / 3600}))"
                           for r in b.itertuples())
        rows += simbad_tap(f"SELECT oid, main_id, otype, nbref, ra, dec FROM basic WHERE {circ}", timeout=120)
        print(f"  {min(i + 40, len(c))}/{len(c)}", flush=True)
    s = pd.DataFrame(rows)
    out = []
    for r in c.itertuples():
        if len(s):
            sep = np.hypot((s.ra - r.ra) * np.cos(np.radians(r.dec)), s.dec - r.dec) * 3600
            m = s[sep < R].assign(sep=sep[sep < R]).sort_values("sep")
        else:
            m = s
        best = m.iloc[0] if len(m) else None
        out.append({"Name": r.Name, "source_id": r.source_id, "simbad_n": len(m),
                    "simbad_main_id": best.main_id if best is not None else None,
                    "simbad_otype": best.otype if best is not None else None,
                    "simbad_nbref": best.nbref if best is not None else None,
                    "simbad_sep": round(float(best.sep), 2) if best is not None else None,
                    "simbad_has_alert": bool(m.main_id.str.contains(r.Name[4:], regex=False).any()) if len(m) else False})
    o = c[["Name", "source_id", "triage"]].merge(pd.DataFrame(out), on=["Name", "source_id"])
    o["simbad_status"] = np.select(
        [o.simbad_n == 0, o.simbad_otype.isin(VAR_TYPES), o.simbad_nbref.fillna(0) >= 3],
        ["NOT_IN_SIMBAD", "KNOWN_VARIABLE", "KNOWN_OBJECT_STUDIED"], "KNOWN_OBJECT_MINOR")
    o.to_csv(RESULTS / f"alert_census{sfx}_simbad.csv", index=False)
    print(o.simbad_status.value_counts().to_string())
    print(pd.crosstab(o.triage, o.simbad_status).to_string())
    print("DONE")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dr4")
