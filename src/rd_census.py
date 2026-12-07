"""Stage 2 of trial #37: turn all-sky red-dwarf v5 hits (results/rd_dimmers.csv) into census rows,
so census_simbad.py, evidence.py and report.py run on them unchanged.

- Gaia Science Alert within 1.5": Name = the alert name, G light curve from the alert (as the census).
- Otherwise Name = "DR4_<source_id>" and the light curve is DR4 epoch photometry (DataLink, slow:
  processed in priority order and resumable, because every light curve is cached).
Priority: not a DR4 YSO first (off-plane YSOs sit in well-studied star-forming regions: Principle 1;
527/899 hits, mostly Taurus/Orion), then not DR4 ECL, then larger G range. Extinction is not corrected (|b| > 10; no GSP-Phot column fetched).
Also used for the FGK-dwarf hits of trial #47 (--pop fgk: results/fgk_dimmers.csv -> alert_census_fgk.csv).
Output: results/alert_census_rd.csv. Usage: python src/rd_census.py [max_dr4_lcs] [--offline] [--pop rd|fgk]
"""
import sys

import numpy as np
import pandas as pd

import alert_lc
import gaia_bulk
import lightcurves
from alert_census import event_features, triage
from tap import DATA, RESULTS, save_csv


ALERT_CACHED = {p.stem for p in (DATA / "alert_lc").glob("*")}


def gaia_lc(name, sid):
    """G light curve for a census Name: the alert light curve if we have it, else DR4 epoch photometry.
    The alerts server (gsaweb) has been down since 2026-12-07, so for alerts without a cached light curve
    the DR4 epoch photometry (bulk CDN; covers 2014.6-2020.1) is used instead of failing (root-cause fix:
    5,800+ pre-2020 alerts had never been light-curve-scanned for this reason)."""
    if not str(name).startswith("DR4_"):
        try:
            return alert_lc.fetch(name)
        except Exception:
            pass
    for f in (lightcurves.LC / f"{int(sid)}.parquet", gaia_bulk.LC_G / f"{int(sid)}.parquet"):  # full, else G-only
        if f.exists():
            return pd.read_parquet(f)
    return pd.DataFrame(columns=["g_obs_time", "g_mag"])


def main(max_dr4=400, pop="rd"):
    d = pd.read_csv(RESULTS / f"{pop}_dimmers.csv", dtype={"source_id": "int64"})
    # the DR4 query's n_g (vari_summary epoch count) would clash with event_features' n_g on merge
    d = d[~d.spurious].rename(columns={"n_g": "n_g_vs"})
    a = pd.read_csv(DATA / "gaia_alerts_index.csv")
    names, comments = [], []
    for r in d.itertuples():
        sep = np.hypot((a.RaDeg - r.ra) * np.cos(np.radians(r.dec)), a.DecDeg - r.dec) * 3600
        k = int(np.argmin(sep.to_numpy()))
        hit = sep.iloc[k] < 1.5
        names.append(a.Name.iloc[k] if hit else f"DR4_{r.source_id}")
        comments.append(a.Comment.iloc[k] if hit else {"rd": "DR4 v5 red-dwarf hit (trial #37)",
                                                        "fgk": "DR4 v5 FGK-dwarf hit (trial #47)",
                                                        "alerts": "DR4 v5 hit of a 2015-2020 alert (trial #52)"}[pop])
    d["Name"], d["Comment"] = names, comments
    d["yso"] = d.best_class.eq("YSO") | d.in_vari_yso.astype(str).str.lower().eq("true")
    d["ecl"] = d.best_class.eq("ECL")  # eclipses are a known explanation: after unclassified stars
    d = d.sort_values(["yso", "ecl", "g_range"], ascending=[True, True, False]).reset_index(drop=True)
    print(f"hits {len(d)}; with an alert {(~d.Name.str.startswith('DR4_')).sum()}; DR4 YSO {d.yso.sum()}", flush=True)
    need = d[d.Name.str.startswith("DR4_") | ~d.Name.isin(ALERT_CACHED)].source_id.head(max_dr4).tolist()
    # Progressive filtering (Principle 3): stage 1 reads G only from the bulk CDN (~12 MB per row group,
    # trial #42); stage 2 reads all colour columns only for stars whose G light curve is a dipping event.
    if need:
        got = gaia_bulk.fetch(need, cols=gaia_bulk.G_COLS, outdir=gaia_bulk.LC_G)
        print(f"stage 1 (G only): {len(got)}/{len(need)} light curves", flush=True)

    def features(frame):
        rng, out = np.random.default_rng(20261207), []
        for r in frame.itertuples():
            try:
                lc = gaia_lc(r.Name, r.source_id)
            except Exception as e:  # gsaweb connect timeouts (2026-12-07): row stays NO_LC
                print(f"  {r.Name}: light curve not fetched ({str(e)[:60]})", flush=True)
                lc = pd.DataFrame()
            out.append({"source_id": r.source_id, **(event_features(lc, rng) if len(lc) else {"n_g": 0})})
        f = frame[["source_id"]].merge(pd.DataFrame(out), on="source_id", how="left")
        f["triage"] = [triage(x) if x.n_g >= 10 else "NO_LC" for _, x in f.iterrows()]
        return f

    f = features(d)
    keep = f[f.triage.isin(["SINGLE_EVENT", "LONG_STATE", "REPEATER"]) & (f.depth >= 0.8) & (f.asym_m > 0.25)]
    full = [s for s in keep.source_id if s in set(need)]  # DR4-light-curve rows only
    if full:
        lightcurves.fetch(full)  # bulk first, DataLink fallback: adds BP/RP for the colour slope
        print(f"stage 2 (all columns): {len(full)} dipping candidates", flush=True)
        f = features(d)  # recompute: the full files now take precedence and carry colours
    d = d.merge(f, on="source_id", how="left")
    d["bp_rp0"] = d.bp_rp  # no extinction correction (see docstring)
    d["dr4_extragal"] = False
    d = d[d.triage != "NO_LC"]  # rows without a light curve yet are added by a later run (cache-first)
    save_csv(d, RESULTS / f"alert_census_{pop}.csv")
    print(d.triage.value_counts().to_string())
    print(pd.crosstab(d.triage, d.yso).to_string())
    print("DONE")


if __name__ == "__main__":
    alert_lc.OFFLINE = "--offline" in sys.argv
    pop = sys.argv[sys.argv.index("--pop") + 1] if "--pop" in sys.argv else "rd"
    args = [x for x in sys.argv[1:] if x not in ("--offline", "--pop", pop)]
    main(int(args[0]) if args else 400, pop)
