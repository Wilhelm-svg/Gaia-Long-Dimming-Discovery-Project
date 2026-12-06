"""Stage 2 of trial #37: turn all-sky red-dwarf v5 hits (results/rd_dimmers.csv) into census rows,
so census_simbad.py, evidence.py and report.py run on them unchanged.

- Gaia Science Alert within 1.5": Name = the alert name, G light curve from the alert (as the census).
- Otherwise Name = "DR4_<source_id>" and the light curve is DR4 epoch photometry (DataLink, slow:
  processed in priority order and resumable, because every light curve is cached).
Priority: not a DR4 YSO first (off-plane YSOs sit in well-studied star-forming regions: Principle 1;
527/899 hits, mostly Taurus/Orion), then not DR4 ECL, then larger G range. Extinction is not corrected (|b| > 10; no GSP-Phot column fetched).
Output: results/alert_census_rd.csv. Usage: python src/rd_census.py [max_dr4_lcs]
"""
import sys
import time

import numpy as np
import pandas as pd

import alert_lc
import lightcurves
from alert_census import event_features, triage
from tap import DATA, RESULTS, save_csv


def gaia_lc(name, sid):
    """G light curve for a census Name: alert light curve, or DR4 epoch photometry for DR4_ names."""
    if str(name).startswith("DR4_"):
        f = lightcurves.LC / f"{int(sid)}.parquet"
        return pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["g_obs_time", "g_mag"])
    return alert_lc.fetch(name)


def main(max_dr4=400):
    d = pd.read_csv(RESULTS / "rd_dimmers.csv", dtype={"source_id": "int64"})
    # the DR4 query's n_g (vari_summary epoch count) would clash with event_features' n_g on merge
    d = d[~d.spurious].rename(columns={"n_g": "n_g_vs"})
    a = pd.read_csv(DATA / "gaia_alerts_index.csv")
    names, comments = [], []
    for r in d.itertuples():
        sep = np.hypot((a.RaDeg - r.ra) * np.cos(np.radians(r.dec)), a.DecDeg - r.dec) * 3600
        k = int(np.argmin(sep.to_numpy()))
        hit = sep.iloc[k] < 1.5
        names.append(a.Name.iloc[k] if hit else f"DR4_{r.source_id}")
        comments.append(a.Comment.iloc[k] if hit else "DR4 v5 red-dwarf hit (trial #37)")
    d["Name"], d["Comment"] = names, comments
    d["yso"] = d.best_class.eq("YSO") | d.in_vari_yso.astype(str).str.lower().eq("true")
    d["ecl"] = d.best_class.eq("ECL")  # eclipses are a known explanation: after unclassified stars
    d = d.sort_values(["yso", "ecl", "g_range"], ascending=[True, True, False]).reset_index(drop=True)
    print(f"hits {len(d)}; with an alert {(~d.Name.str.startswith('DR4_')).sum()}; DR4 YSO {d.yso.sum()}", flush=True)
    need = d[d.Name.str.startswith("DR4_")].source_id.head(max_dr4).tolist()
    for attempt in range(8 if need else 0):  # ESA DataLink 503s come in bursts (2026-12-07): retry later
        got = lightcurves.fetch(need, chunk=10)
        print(f"DataLink pass {attempt + 1}: {len(got)}/{len(need)} light curves cached", flush=True)
        if len(got) == len(need):
            break
        time.sleep(300)
    rng = np.random.default_rng(20261207)
    feats = []
    for r in d.itertuples():
        try:
            lc = gaia_lc(r.Name, r.source_id)
        except Exception as e:  # gsaweb connect timeouts (2026-12-07): row stays NO_LC, retried next run
            print(f"  {r.Name}: light curve not fetched ({str(e)[:60]})", flush=True)
            lc = pd.DataFrame()
        feats.append({"source_id": r.source_id, **(event_features(lc, rng) if len(lc) else {"n_g": 0})})
    d = d.merge(pd.DataFrame(feats), on="source_id", how="left")
    d["triage"] = [triage(r) if r.n_g >= 10 else "NO_LC" for _, r in d.iterrows()]
    d["bp_rp0"] = d.bp_rp  # no extinction correction (see docstring)
    d["dr4_extragal"] = False
    d = d[d.triage != "NO_LC"]  # rows without a light curve yet are added by a later run (cache-first)
    save_csv(d, RESULTS / "alert_census_rd.csv")
    print(d.triage.value_counts().to_string())
    print(pd.crosstab(d.triage, d.yso).to_string())
    print("DONE")


if __name__ == "__main__":
    alert_lc.OFFLINE = "--offline" in sys.argv
    args = [x for x in sys.argv[1:] if x != "--offline"]
    main(int(args[0]) if args else 400)
