"""Second-stage vetting for census single events: literature grep, DR4 colour, SkyMapper, VSX.

Shortlist rule (fixed before looking at these sources' colours or SkyMapper data):
census triage SINGLE_EVENT, depth >= 1 mag, not CV-like (blue_subMS), DR4 class not LPV/YSO
(those classes are lower novelty per hour; they stay in the census table, not vetoed).
Step 0 is a grep of the competitor/DR4 full texts we hold (scratch/lit, scratch/dr4_fulltext) for the
alert name, the Gaia id and the RA to 3 decimals: this caught Gaia19aow in Tzanidakis+2025.
Output: results/census_shortlist[_post].csv
Usage: python src/shortlist.py [dr4|post]
"""
import json
import sys

import numpy as np
import pandas as pd
import requests

import alert_lc
import lightcurves
import skymapper
from alert_census import colour_label, event_features
from tap import ROOT, RESULTS

TEXTS = [p for d in ("scratch/lit", "scratch/dr4_fulltext") for p in (ROOT / d).glob("*.txt")]


def lit_hits(name, sid, ra):
    keys = [name, str(sid), f"{ra:.3f}"]
    hits = []
    for p in TEXTS:
        t = p.read_text(encoding="utf-8", errors="ignore")
        if any(k in t for k in keys):
            hits.append(p.name)
    return ";".join(hits)


def vsx(ra, dec):
    r = requests.get("https://vsx.aavso.org/index.php", timeout=60,
                     params={"view": "api.list", "ra": ra, "dec": dec, "radius": 5 / 3600, "format": "json"})
    o = (r.json().get("VSXObjects") or {}).get("VSXObject") or []
    return (o[0].get("Name"), o[0].get("VariabilityType")) if o else (None, None)


def main(scope="dr4"):
    suffix = "" if scope == "dr4" else "_post"
    c = pd.read_csv(RESULTS / f"alert_census{suffix}.csv", dtype={"source_id": "int64"})
    s = c[(c.triage == "SINGLE_EVENT") & (c.depth >= 1) & ~c.blue_subMS.fillna(False)
          & ~c.best_class.isin(["LPV", "YSO"])].copy()
    print(f"shortlist ({scope}): {len(s)}", flush=True)
    lcs = lightcurves.fetch(s.source_id.tolist()) if scope == "dr4" else {}
    rows, rng = [], np.random.default_rng(7)
    for r in s.itertuples():
        row = {"Name": r.Name, "source_id": r.source_id, "lit_hits": lit_hits(r.Name, r.source_id, r.ra)}
        if r.source_id in lcs:
            f = event_features(lcs[r.source_id], rng)
            row.update({k: f.get(k) for k in ("col_slope", "col_slope_err", "n_col_faint")})
            row["colour"] = colour_label({**f, "ism_slope": r.ism_slope})
        if r.dec < 5:
            try:
                a = alert_lc.fetch(r.Name)
                res, _ = skymapper.compare(skymapper.fetch(r.source_id, r.ra, r.dec), a.g_obs_time.to_numpy(),
                                           a.g_mag.to_numpy())
                row.update(res)
            except Exception as e:
                row["sm_err"] = str(e)[:80]
        try:
            row["vsx_name"], row["vsx_type"] = vsx(r.ra, r.dec)
        except Exception as e:
            row["vsx_err"] = str(e)[:60]
        rows.append(row)
        print(json.dumps(row, default=str), flush=True)
    out = s.drop(columns=["col_slope", "col_slope_err", "n_col_faint", "colour"], errors="ignore").merge(
        pd.DataFrame(rows), on=["Name", "source_id"], how="left")
    out.to_csv(RESULTS / f"census_shortlist{suffix}.csv", index=False)
    cols = ["Name", "best_class", "gmag", "bp_rp0", "abs_g", "dec", "depth", "faint_span_d", "colour",
            "verdict", "sm_max_dSM", "vsx_type", "lit_hits"]
    with pd.option_context("display.width", 250, "display.max_colwidth", 40):
        print(out[[c for c in cols if c in out]].to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dr4")
