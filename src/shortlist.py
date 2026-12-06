"""Second-stage vetting for census single events: DR4 colour slope, SkyMapper (south), VSX.

Shortlist rule (fixed before looking at these sources' colours or SkyMapper data):
census triage SINGLE_EVENT, depth >= 1 mag, not CV-like (blue_subMS), DR4 class not LPV/YSO
(those classes are lower novelty per hour; they stay in the census table, not vetoed).
Output: results/census_shortlist.csv
"""
import json

import numpy as np
import pandas as pd
import requests

import alert_lc
import lightcurves
import skymapper
from alert_census import colour_label, event_features
from tap import RESULTS


def vsx(ra, dec):
    r = requests.get("https://vsx.aavso.org/index.php", timeout=60,
                     params={"view": "api.list", "ra": ra, "dec": dec, "radius": 5 / 3600, "format": "json"})
    o = (r.json().get("VSXObjects") or {}).get("VSXObject") or []
    return (o[0].get("Name"), o[0].get("VariabilityType")) if o else (None, None)


def main():
    c = pd.read_csv(RESULTS / "alert_census.csv", dtype={"source_id": "int64"})
    s = c[(c.triage == "SINGLE_EVENT") & (c.depth >= 1) & ~c.blue_subMS.fillna(False)
          & ~c.best_class.isin(["LPV", "YSO"])].copy()
    print(f"shortlist: {len(s)}", flush=True)
    lcs = lightcurves.fetch(s.source_id.tolist())
    rows, rng = [], np.random.default_rng(7)
    for r in s.itertuples():
        row = {"Name": r.Name, "source_id": r.source_id}
        if r.source_id in lcs:
            f = event_features(lcs[r.source_id], rng)
            row.update({k: f.get(k) for k in ("col_slope", "col_slope_err", "n_col_faint")})
            row["colour"] = colour_label({**f, "ism_slope": r.ism_slope})
        if r.dec < 5:
            try:
                a = alert_lc.fetch(r.Name)
                res, pairs = skymapper.compare(skymapper.fetch(r.source_id, r.ra, r.dec), a.g_obs_time.to_numpy(),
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
    out.to_csv(RESULTS / "census_shortlist.csv", index=False)
    cols = ["Name", "best_class", "gmag", "bp_rp", "abs_g", "dec", "depth", "faint_span_d", "col_slope",
            "colour", "verdict", "sm_max_dSM", "vsx_name", "vsx_type"]
    with pd.option_context("display.width", 250):
        print(out[[c for c in cols if c in out]].to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
