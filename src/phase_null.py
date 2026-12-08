"""Trial #63: false-alarm probability of the phase-locked RV detections of #62 (look-elsewhere control).

Null: the RV values carry no information about orbital phase. Permute the epoch RVs (with their errors)
among the epoch times 20,000 times per star, refit v = gamma + K s(t) (same code as #62) and count how often
snr >= the observed snr AND 0.7 < |K|/K_pred < 1.3 (the full DARK_CONFIRMED condition).
Pre-registered (docs/trial_log.md #63): a detection SURVIVES if p_null < 0.05 / N_tested, N_tested = number of
#62 candidates with >= 8 epochs (Bonferroni over every candidate we looked at). Controls get the same test
and must survive at >= 90% of their #62 DARK_CONFIRMED cases (otherwise the null is too strict to use).
Output: results/phase_null.csv. Usage: python src/phase_null.py
"""
import numpy as np
import pandas as pd

import gaia_bulk
from gaia_time import dr4_tperi_to_gaia
from phase_rvtest import shape
from rv_epochs import COLS, OUT, clean, epochs
from tap import RESULTS, save_csv

NPERM = 20000
RNG = np.random.default_rng(63)


def snr_ratio_many(V, E, x, Kp):
    """V, E: (n_perm, n) permuted RVs and errors; x: (n,) fixed shape. Vectorised version of phase_rvtest.fit."""
    W = 1 / E ** 2
    S0, S1, S2 = W.sum(1), (W * x).sum(1), (W * x * x).sum(1)
    T0, T1 = (W * V).sum(1), (W * V * x).sum(1)
    det = S0 * S2 - S1 ** 2
    g = (S2 * T0 - S1 * T1) / det
    K = (S0 * T1 - S1 * T0) / det
    chi = (W * (V - g[:, None] - K[:, None] * x) ** 2).sum(1)
    red = np.maximum(chi / max(V.shape[1] - 2, 1), 1.0)
    sK = np.sqrt(S0 / det * red)
    return np.abs(K) / sK, np.abs(K) / Kp


def main(src="phase_rvtest.csv", out="phase_null.csv"):
    r = pd.read_csv(RESULTS / src, dtype={"source_id": "int64"})
    if "grvs" not in r:
        r["grvs"] = np.nan
    n_tested = int(((r.set == "candidate") & r.snr.notna()).sum())
    thr = 0.05 / n_tested
    todo = r[r.verdict == "DARK_CONFIRMED"]
    print(f"N_tested candidates {n_tested}; threshold p < {thr:.1e}; testing {len(todo)} DARK_CONFIRMED", flush=True)
    got = gaia_bulk.fetch(todo.source_id.tolist(), cols=COLS, outdir=OUT, product="rv_single")
    rows = []
    for t in todo.itertuples():
        d = clean(got[t.source_id])
        tt, vv, ee = (d[c].to_numpy(float) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
        tt, vv, ee = epochs(tt, vv, ee)
        x = shape(tt, t.period, t.eccentricity, dr4_tperi_to_gaia(t.t_periastron), t.arg_periastron)
        idx = np.argsort(RNG.random((NPERM, len(vv))), axis=1)
        snr, ratio = snr_ratio_many(vv[idx], ee[idx], x, t.K_pred)
        hits = int(np.sum((snr >= t.snr) & (ratio > 0.7) & (ratio < 1.3)))
        p = (hits + 1) / (NPERM + 1)
        rows.append({"source_id": t.source_id, "set": t.set, "grvs": t.grvs, "snr": t.snr, "ratio": t.ratio, "n_epochs": t.n_epochs,
                     "max_null_snr": float(snr.max()), "p_null": p, "survives": p < thr})
        print(f"  {t.set} {t.source_id}: snr {t.snr:.1f}, null max {snr.max():.1f}, p {p:.1e} {'SURVIVES' if p < thr else ''}", flush=True)
    res = pd.DataFrame(rows)
    save_csv(res, RESULTS / out)
    c = res[res.set == "control"]
    print(f"controls surviving: {int(c.survives.sum())}/{len(c)} -> null usable: {'YES' if c.survives.mean() >= 0.9 else 'NO'}")
    k = res[res.set == "candidate"]
    print(f"candidates surviving: {int(k.survives.sum())}/{len(k)}")
    print("DONE")


if __name__ == "__main__":
    import sys
    # Usage: phase_null.py [src.csv out.csv nperm]; #64 needs more permutations (Bonferroni over ~1,000 stars)
    if len(sys.argv) > 3:
        NPERM = int(sys.argv[3])
    main(*sys.argv[1:3]) if len(sys.argv) > 2 else main()
