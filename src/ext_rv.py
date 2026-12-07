"""Trial #55b: independent-spectrograph RVs for the #55 targets (massive compact-companion candidates and
controls), from two archives that are up while CDS/VizieR TAP are down:
  - SDSS DR17 APOGEE through SkyServer's SQL web service (skyserver.sdss.org/dr17/SkyServerWS/SearchTools/
    SqlSearch; found 2026-12-07): apogeeStar (nvisits, vscatter) and apogeeVisit (per-visit RVs).
  - LAMOST DR6 low- and medium-resolution spectra on GAVO DC (lamost6.ssa_lrs / ssa_mrs, as in #44g).
Each target: nearest match within 3 arcsec. Per target we report the external RV range and compare it with the
DR4 astrometric prediction K_pred from results/cc_rvtest.csv (a range much larger than 2 K_pred means extra
velocity variation, e.g. an inner binary; a range near 0 with many epochs spread over the orbit and large
K_pred contradicts the orbit). Descriptive; no pass/fail. Output: results/ext_rv.csv, results/ext_rv_epochs.csv.
"""
import io
import time

import numpy as np
import pandas as pd
import requests

from tap import RESULTS, save_csv

SKY = "https://skyserver.sdss.org/dr17/SkyServerWS/SearchTools/SqlSearch"
GAVO = "https://dc.g-vo.org/tap/sync"
R = 3 / 3600


def sky(sql):
    for k in range(4):
        try:
            r = requests.get(SKY, params={"cmd": sql, "format": "csv"}, timeout=120)
            if r.status_code == 200:
                txt = "\n".join(l for l in r.text.splitlines() if not l.startswith("#Table"))
                return pd.read_csv(io.StringIO(txt)) if txt.strip() else pd.DataFrame()
            last = f"HTTP {r.status_code}"
        except Exception as e:
            last = str(e)[:100]
        time.sleep(10 * (k + 1))
    raise RuntimeError(last)


def gavo(q):
    for k in range(3):
        try:
            r = requests.post(GAVO, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=180)
            if r.status_code == 200:
                return pd.read_csv(io.StringIO(r.text))
            last = f"HTTP {r.status_code}"
        except Exception as e:
            last = str(e)[:100]
        time.sleep(10 * (k + 1))
    raise RuntimeError(last)


def main():
    t = pd.read_csv(RESULTS / "cc_rvtest.csv", dtype={"source_id": "int64"})
    pos = pd.read_parquet("data/dr4_nss_astro.parquet", columns=["source_id", "ra", "dec"]).drop_duplicates("source_id")
    if "ra" not in t:
        t = t.merge(pos, on="source_id", how="left")
    rows, ep = [], []
    for r in t.itertuples():
        out = {"source_id": r.source_id}
        dec_w = R / max(np.cos(np.radians(r.dec)), 0.05)
        try:
            a = sky(f"SELECT apogee_id, ra, dec, nvisits, vhelio_avg, vscatter, verr FROM apogeeStar WHERE "
                    f"ra BETWEEN {r.ra - dec_w} AND {r.ra + dec_w} AND dec BETWEEN {r.dec - R} AND {r.dec + R}")
            if len(a):
                a = a.sort_values("nvisits", ascending=False).iloc[0]
                out.update({"apogee_id": a.apogee_id, "apogee_nvisits": a.nvisits, "apogee_vscatter": a.vscatter})
                if a.nvisits >= 2:
                    v = sky(f"SELECT mjd, vhelio, vrelerr FROM apogeeVisit WHERE apogee_id = '{a.apogee_id}'")
                    for x in v.itertuples():
                        ep.append({"source_id": r.source_id, "survey": "APOGEE", "mjd": x.mjd, "rv": x.vhelio, "e_rv": x.vrelerr})
            else:
                out["apogee_nvisits"] = 0
        except RuntimeError as e:
            out["apogee_error"] = str(e)
        try:
            for tab in ("lamost6.ssa_mrs", "lamost6.ssa_lrs"):
                rv = "rv_br1, rv_br1_err" if tab.endswith("mrs") else "ssa_redshift * 299792.458 AS rv_br1, z_err * 299792.458 AS rv_br1_err"
                l = gavo(f"SELECT ssa_dateobs AS mjd, {rv} FROM {tab} WHERE 1=CONTAINS(ssa_location, CIRCLE('ICRS', {r.ra}, {r.dec}, {R}))")
                for x in l.itertuples():
                    ep.append({"source_id": r.source_id, "survey": tab.split(".")[1], "mjd": x.mjd, "rv": x.rv_br1, "e_rv": x.rv_br1_err})
        except RuntimeError as e:
            out["lamost_error"] = str(e)
        rows.append(out)
    e = pd.DataFrame(ep, columns=["source_id", "survey", "mjd", "rv", "e_rv"])
    save_csv(e, RESULTS / "ext_rv_epochs.csv")
    e = e[e.rv.notna() & (e.rv.abs() < 1000)]
    g = e.groupby("source_id").agg(n_ext=("rv", "size"), ext_range=("rv", lambda x: x.max() - x.min()),
                                   ext_med_err=("e_rv", "median"), surveys=("survey", lambda x: ",".join(sorted(set(x)))))
    d = t.merge(pd.DataFrame(rows), on="source_id", how="left").merge(g, on="source_id", how="left")
    d["range_over_2K"] = d.ext_range / (2 * d.K_pred)
    save_csv(d, RESULTS / "ext_rv.csv")
    pd.set_option("display.width", 250)
    print(f"{len(d)} targets; APOGEE matches {(d.apogee_nvisits > 0).sum()}, with >= 2 visits {(d.apogee_nvisits >= 2).sum()}; "
          f"any external RV {d.n_ext.notna().sum()}, >= 2 epochs {(d.n_ext >= 2).sum()}; errors: "
          f"APOGEE {d.get('apogee_error', pd.Series(dtype=str)).notna().sum()}, LAMOST {d.get('lamost_error', pd.Series(dtype=str)).notna().sum()}")
    cols = ["source_id", "set", "period", "K_pred", "verdict", "n_ext", "surveys", "ext_range", "ext_med_err", "range_over_2K",
            "apogee_nvisits", "apogee_vscatter"]
    print(d[d.n_ext >= 2].sort_values(["set", "range_over_2K"])[[c for c in cols if c in d]].round(2).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
