"""Trial #27: validate SkyMapper DR4 as an independent southern check of Gaia fades (pre-registered).

Positives: V1 alert dimmers (results/validation_v1.csv) with dec < 0.
Null: the same stars, with a fake +1 mag, 100-d dip injected into the Gaia curve only, centred on a
SkyMapper epoch taken while Gaia was at baseline. A correct check must not "confirm" these.
S1: CONFIRMS fraction among positives with overlap >= 0.60.  S2: CONFIRMS fraction on the null <= 0.05.
Output: results/skymapper_validation.csv, results/skymapper_validation_summary.json
"""
import json

import numpy as np
import pandas as pd

import alert_lc
import skymapper
from tap import RESULTS
from validate_alerts import wilson

GAIA_T0, MJD_TO_JD = skymapper.GAIA_T0, skymapper.MJD_TO_JD


def gaia_g(lc):
    ok = np.isfinite(lc.g_mag) & np.isfinite(lc.g_obs_time)
    t, g = lc.g_obs_time[ok].to_numpy(float), lc.g_mag[ok].to_numpy(float)
    if len(g) < 10:
        raise ValueError(f"only {len(g)} Gaia epochs")
    return t, g


def main(seed=20261208, tag=""):
    v = pd.read_csv(RESULTS / "validation_v1.csv", dtype={"source_id": "int64"})
    pos = v[v.DecDeg < 0].reset_index(drop=True)
    print(f"southern alert dimmers: {len(pos)}; seed {seed}; min_filters {skymapper.MIN_FILTERS}", flush=True)
    rows, rng = [], np.random.default_rng(seed)
    for r in pos.itertuples():
        row = {"Name": r.Name, "source_id": r.source_id, "dec": r.DecDeg}
        try:  # Gaia G from the alert light curve (DataLink too slow; G is all compare() needs)
            t, g = gaia_g(alert_lc.fetch(r.Name))
        except Exception as e:
            rows.append({**row, "verdict": "NO_GAIA_LC", "err": str(e)[:80]})
            continue
        sm = skymapper.fetch(r.source_id, r.RaDeg, r.DecDeg)
        res, _ = skymapper.compare(sm, t, g)
        row.update(res)
        # Null: fake Gaia-only dip at a SkyMapper epoch where Gaia was at baseline.
        if len(sm):
            t_sm = sm.mjd.to_numpy(float) + MJD_TO_JD - GAIA_T0
            dG = np.interp(t_sm, np.sort(t), g[np.argsort(t)]) - np.quantile(g, 0.2)
            cand = t_sm[(np.abs(dG) < 0.2) & (t_sm > t.min()) & (t_sm < t.max())]
            # The fake dip must cover both Gaia epochs bracketing the SkyMapper epoch (<= 200 d apart),
            # otherwise the null would be untestable by construction; half-width = max(50 d, distance).
            if len(cand):
                c = rng.choice(cand)
                ts = np.sort(t)
                k = np.searchsorted(ts, c)
                half = max(50.0, c - ts[k - 1] + 1, ts[k] - c + 1)
                # diagnostics only (trial #33a): how well Gaia constrains the star at the null epoch
                row["null_gap_d"] = round(float(ts[k] - ts[k - 1]), 1)
                row["frac_faint"] = round(float(np.mean(g > np.quantile(g, 0.2) + 0.5)), 3)
                g_fake = g + 1.0 * (np.abs(t - c) <= half)
                _, npairs = skymapper.compare(sm, t, g_fake)
                # Judge only SkyMapper epochs inside the fake dip: the star's real fades elsewhere must
                # not count (harness defect of the first run, trial #27a).
                if len(npairs):
                    npairs = npairs[np.abs(npairs.mjd + MJD_TO_JD - GAIA_T0 - c) <= half]
                row["null_verdict"] = skymapper.verdict_of(npairs)["verdict"]
        rows.append(row)
        print(json.dumps({k: row.get(k) for k in ("Name", "verdict", "sm_n", "sm_pairs", "sm_max_dSM",
                                                  "null_verdict")}, default=str), flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(RESULTS / f"skymapper_validation{tag}.csv", index=False)
    usable = d[d.verdict.isin(["SM_CONFIRMS", "SM_CONTRADICTS", "SM_WEAK"])]
    k, n = int((usable.verdict == "SM_CONFIRMS").sum()), len(usable)
    nul = d[d.get("null_verdict", pd.Series(dtype=str)).notna()] if "null_verdict" in d else d.iloc[0:0]
    kn, nn = int((nul.null_verdict == "SM_CONFIRMS").sum()), len(nul)
    s = {"positives": len(d), "with_overlap": n, "coverage": n / max(len(d), 1),
         "S1_confirm_frac": k / max(n, 1), "S1_ci95": wilson(k, n), "S1_pass": n > 0 and k / n >= 0.60,
         "null_trials": nn, "S2_false_confirm_frac": kn / max(nn, 1), "S2_ci95": wilson(kn, nn),
         "S2_pass": nn > 0 and kn / nn <= 0.05,
         "verdict_counts": d.verdict.value_counts().to_dict(),
         "null_counts": nul.null_verdict.value_counts().to_dict() if nn else {}}
    (RESULTS / f"skymapper_validation_summary{tag}.json").write_text(json.dumps(s, indent=2, default=float))
    print(json.dumps(s, indent=2, default=float))
    print("DONE")


if __name__ == "__main__":
    import sys
    # trial #33: python src/validate_skymapper.py 20261209 _t33
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 20261208, sys.argv[2] if len(sys.argv) > 2 else "")
