"""Track-B injection/recovery test (pre-registered as trial #25).

Injects box and triangular dimmings into quiet cached Gaia G light curves at their actual sampling.
Reports frozen v3 and v4 summary-statistic recovery by depth/duration. Null tests use original,
time-scrambled and brightening-injected curves. This validates the cheap vari_summary selection,
not later crowding/catalogue/verification stages.

Usage: python src/inject_dimming.py [placements_per_cell, default 25]
Outputs: results/injection_trials.parquet, results/injection_recovery.csv,
         results/injection_summary.json
"""
import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import skew

from tap import DATA, RESULTS

DEPTHS = [0.25, 0.5, 1.0, 2.0, 4.0]
DURATIONS = [10, 30, 100, 300, 700, 1400]
SHAPES = ["box", "triangle"]
SEED = 20261206


def abbe(y):
    y = np.asarray(y, float)
    if len(y) < 3 or np.var(y, ddof=1) <= 0:
        return np.nan
    return float(np.sum(np.diff(y) ** 2) / (2 * (len(y) - 1) * np.var(y, ddof=1)))


def features(t, y):
    o = np.argsort(t)
    y = np.asarray(y, float)[o]
    return {"n_g": len(y), "g_range": float(np.max(y) - np.min(y)),
            "g_skew": float(skew(y, bias=False)), "g_abbe": abbe(y)}


def signature(f, version):
    if f["n_g"] < 40 or f["g_range"] <= 0.45:
        return False
    if version == "v3":
        return ((f["g_skew"] > 1.5 and f["g_abbe"] < 0.65)
                or (f["g_abbe"] < 0.05 and f["g_range"] > 1.0))
    return ((f["g_skew"] > 1.2 and f["g_abbe"] < 0.65)
            or (f["g_abbe"] < 0.15 and f["g_range"] > 1.0))


def inject(t, y, start, duration, depth, shape, sign=1):
    z = np.asarray(y, float).copy()
    phase = (t - start) / duration
    inside = (phase >= 0) & (phase <= 1)
    if shape == "box":
        profile = inside.astype(float)
    else:
        profile = np.where(inside, 1 - np.abs(2 * phase - 1), 0.0)
    return z + sign * depth * profile, int(inside.sum())


def quiet_curves():
    rows = []
    for f in glob.glob(str(DATA / "lc" / "*.parquet")):
        d = pd.read_parquet(f)
        ok = np.isfinite(d.g_mag) & np.isfinite(d.g_obs_time)
        if ok.sum() < 40:
            continue
        t, y = d.loc[ok, "g_obs_time"].to_numpy(float), d.loc[ok, "g_mag"].to_numpy(float)
        amp = np.quantile(y, 0.95) - np.quantile(y, 0.05)
        if amp < 0.05 and np.ptp(y) < 0.20:
            rows.append((int(d.source_id.iloc[0]), t, y))
    return rows


def main(n_place=25):
    curves = quiet_curves()
    if len(curves) < 10:
        raise RuntimeError(f"Only {len(curves)} quiet curves; need >=10")
    print(f"quiet curves: {len(curves)}", flush=True)
    rng = np.random.default_rng(SEED)
    rows = []
    # Nulls: unchanged and time-scrambled ordering (same marginal distribution).
    for sid, t, y in curves:
        for null, yy in (("original", y), ("scrambled", y[rng.permutation(len(y))])):
            f = features(t, yy)
            rows.append({"source_id": sid, "kind": "null", "shape": null, "depth": 0.0,
                         "duration": 0, "n_in_event": 0, **f,
                         "v3": signature(f, "v3"), "v4": signature(f, "v4")})
    for sid, t, y in curves:
        span0, span1 = float(np.min(t)), float(np.max(t))
        for depth in DEPTHS:
            for duration in DURATIONS:
                for shape in SHAPES:
                    for _ in range(n_place):
                        # Start uniformly across the observed baseline; partial edge events are allowed.
                        start = rng.uniform(span0 - duration / 2, span1 - duration / 2)
                        for kind, sign in (("dimming", 1), ("brightening", -1)):
                            yy, n_in = inject(t, y, start, duration, depth, shape, sign)
                            f = features(t, yy)
                            rows.append({"source_id": sid, "kind": kind, "shape": shape, "depth": depth,
                                         "duration": duration, "n_in_event": n_in, **f,
                                         "v3": signature(f, "v3"), "v4": signature(f, "v4")})
    d = pd.DataFrame(rows)
    d.to_parquet(RESULTS / "injection_trials.parquet", index=False)
    dim = d[d.kind == "dimming"]
    tab = dim.groupby(["shape", "depth", "duration"]).agg(
        n=("v4", "size"), mean_points=("n_in_event", "mean"), cadence_seen=("n_in_event", lambda x: (x > 0).mean()),
        v3_recall=("v3", "mean"), v4_recall=("v4", "mean")).reset_index()
    tab.to_csv(RESULTS / "injection_recovery.csv", index=False)
    target = dim[(dim.depth >= 1) & dim.duration.between(100, 700)]
    null = d[d.kind.isin(["null", "brightening"])]
    summary = {
        "quiet_curves": len(curves), "placements_per_cell_per_source": n_place,
        "n_dimming_trials": len(dim), "n_null_trials": len(null),
        "target_v3_recall": float(target.v3.mean()), "target_v4_recall": float(target.v4.mean()),
        "target_gain": float(target.v4.mean() - target.v3.mean()),
        "null_v3_rate": float(null.v3.mean()), "null_v4_rate": float(null.v4.mean()),
    }
    summary["I1_pass"] = summary["target_v4_recall"] >= 0.50
    summary["I2_pass"] = summary["target_gain"] >= 0.10
    summary["I3_pass"] = (summary["null_v4_rate"] <= 0.05
                          and summary["null_v4_rate"] <= 2 * max(summary["null_v3_rate"], 1 / len(null)))
    (RESULTS / "injection_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2), flush=True)
    print("\nRecall by depth/duration (averaged over shapes):")
    print(tab.groupby(["depth", "duration"])[["cadence_seen", "v3_recall", "v4_recall"]].mean().round(3).to_string())
    print("DONE")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 25)
