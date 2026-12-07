"""Trial #44g: independent-spectrograph RVs for the RV orbit candidates, from LAMOST DR6 (medium- and
low-resolution) and RAVE on GAVO's TAP service (dc.g-vo.org; found by the 2026-12-07 service search; VizieR
and CDS are not needed). A star whose LAMOST/RAVE RVs differ from each other, or from the Gaia median, by far
more than their errors is independently confirmed as RV variable.
Positive controls: the 6 known binaries in results/rv_candidates_checked.csv (4 with DR3 SB1 orbits).
Output: results/rv_external.csv. Usage: python src/rv_external.py
"""
import io

import numpy as np
import pandas as pd
import requests

from tap import RESULTS, save_csv

GAVO = "https://dc.g-vo.org/tap/sync"
C = 299792.458
QUERIES = {
    # ssa_location is the indexed position column of the SSA tables; a CONTAINS on POINT(ra, dec) is a full
    # scan of millions of spectra (the first run of this script sat for > 10 min on the first star)
    "lamost_mrs": "SELECT ra, dec, ssa_dateobs AS mjd, rv_br1 AS rv, rv_br1_err AS e_rv FROM lamost6.ssa_mrs "
                  "WHERE 1=CONTAINS(ssa_location, CIRCLE('ICRS', {ra}, {dec}, {r}))",
    "lamost_lrs": "SELECT ra, dec, ssa_dateobs AS mjd, ssa_redshift * 299792.458 AS rv, z_err * 299792.458 AS e_rv "
                  "FROM lamost6.ssa_lrs WHERE 1=CONTAINS(ssa_location, CIRCLE('ICRS', {ra}, {dec}, {r}))",
    "rave": "SELECT raj2000 AS ra, dej2000 AS dec, obsdate AS mjd, rv, e_rv FROM rave.main "
            "WHERE 1=CONTAINS(POINT('ICRS', raj2000, dej2000), CIRCLE('ICRS', {ra}, {dec}, {r}))",
}


def tap(q):
    for attempt in range(3):
        try:
            r = requests.post(GAVO, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=180)
            r.raise_for_status()
            return pd.read_csv(io.StringIO(r.text))
        except Exception as e:
            last = e
    raise RuntimeError(str(last)[:120])


def main():
    c = pd.read_csv(RESULTS / "rv_candidates_checked.csv", dtype={"source_id": "int64"})
    rows = []
    for s in c.itertuples():
        for name, q in QUERIES.items():
            try:
                d = tap(q.format(ra=s.ra, dec=s.dec, r=3 / 3600))
                for x in d.itertuples():
                    rows.append({"source_id": s.source_id, "survey": name, "mjd": x.mjd, "rv": x.rv, "e_rv": x.e_rv})
                if d.empty:
                    rows.append({"source_id": s.source_id, "survey": name, "result": "NONE"})
            except Exception as e:
                rows.append({"source_id": s.source_id, "survey": name, "result": f"ERROR {e}"})
    e = pd.DataFrame(rows)
    save_csv(e, RESULTS / "rv_external_epochs.csv")
    ep = e[e.rv.notna()] if "rv" in e else e.iloc[0:0]
    summ = []
    for s in c.itertuples():
        x = ep[ep.source_id == s.source_id]
        g = pd.read_parquet(RESULTS.parent / "data" / "rv_epoch" / f"{s.source_id}.parquet")
        gmed = float(g.radial_velocity.median())
        summ.append({"source_id": s.source_id, "status": s.status, "n_ext": len(x),
                     "ext_surveys": ",".join(sorted(x.survey.unique())), "ext_rv_range": float(np.ptp(x.rv)) if len(x) > 1 else np.nan,
                     "ext_minus_gaia_median": float((x.rv - gmed).abs().max()) if len(x) else np.nan,
                     "gaia_amp_clean": s.amp_clean, "gaia_median": gmed,
                     "errors": int(e[(e.source_id == s.source_id) & e.get("result", pd.Series(dtype=str)).astype(str).str.startswith("ERROR")].shape[0])})
    r = pd.DataFrame(summ)
    r["independent_variable"] = (r.ext_rv_range > 20) | (r.ext_minus_gaia_median > 0.4 * r.gaia_amp_clean)
    save_csv(r, RESULTS / "rv_external.csv")
    pd.set_option("display.width", 220)
    print(r.round(1).to_string(index=False))
    print(ep.groupby("survey").size().to_dict())
    print("DONE")


if __name__ == "__main__":
    main()
