"""Fresh-seed validation of directional v5 (pre-registered trial #26).

The v5 rule deliberately excludes the sign-invariant low-Abbe/range branch. Multi-year state changes
must be searched with alerts or an external historical baseline, because Gaia summary statistics alone
cannot tell whether such a state is a dimming or a brightening.
"""
import json

import numpy as np
import pandas as pd

from inject_dimming import DEPTHS, DURATIONS, SHAPES, features, inject, quiet_curves
from tap import RESULTS

SEED = 20261207
N_PLACE = 25


def v5(f):
    return (f["n_g"] >= 40 and f["g_range"] > 0.45 and f["g_skew"] > 1.2 and f["g_abbe"] < 0.65)


def main():
    curves = quiet_curves()
    rng = np.random.default_rng(SEED)
    rows = []
    for sid, t, y in curves:
        for kind, yy in (("original", y), ("scrambled", y[rng.permutation(len(y))])):
            f = features(t, yy)
            rows.append({"source_id": sid, "kind": kind, "shape": kind, "depth": 0.0, "duration": 0,
                         "n_in_event": 0, "detected": v5(f), **f})
        for depth in DEPTHS:
            for duration in DURATIONS:
                for shape in SHAPES:
                    for _ in range(N_PLACE):
                        start = rng.uniform(float(np.min(t)) - duration / 2, float(np.max(t)) - duration / 2)
                        for kind, sign in (("dimming", 1), ("brightening", -1)):
                            yy, n_in = inject(t, y, start, duration, depth, shape, sign)
                            f = features(t, yy)
                            rows.append({"source_id": sid, "kind": kind, "shape": shape, "depth": depth,
                                         "duration": duration, "n_in_event": n_in, "detected": v5(f), **f})
    d = pd.DataFrame(rows)
    d.to_parquet(RESULTS / "directional_validation_trials.parquet", index=False)
    target = d[(d.kind == "dimming") & (d.depth >= 1) & d.duration.between(100, 700)]
    null = d[d.kind.isin(["original", "scrambled", "brightening"])]
    shape_fp = d[d.kind == "brightening"].groupby("shape").detected.mean().to_dict()
    s = {"seed": SEED, "quiet_curves": len(curves), "target_trials": len(target), "null_trials": len(null),
         "target_recall": float(target.detected.mean()), "null_false_positive": float(null.detected.mean()),
         "brightening_false_positive_by_shape": {k: float(v) for k, v in shape_fp.items()}}
    s["J1_pass"] = s["target_recall"] >= 0.65
    s["J2_pass"] = s["null_false_positive"] <= 0.02
    s["J3_pass"] = max(shape_fp.values()) <= 0.03
    (RESULTS / "directional_validation_summary.json").write_text(json.dumps(s, indent=2))
    tab = d[d.kind == "dimming"].groupby(["shape", "depth", "duration"]).agg(
        n=("detected", "size"), cadence_seen=("n_in_event", lambda x: (x > 0).mean()),
        recall=("detected", "mean")).reset_index()
    tab.to_csv(RESULTS / "directional_validation_recovery.csv", index=False)
    print(json.dumps(s, indent=2))
    print(tab.groupby(["depth", "duration"])[["cadence_seen", "recall"]].mean().round(3).to_string())
    print("DONE")


if __name__ == "__main__":
    main()
