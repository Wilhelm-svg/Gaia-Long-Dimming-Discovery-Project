"""Trial #44d: epoch-RV check of the top RV anomalies (results/rv_top.csv) from the bulk CDN
(RvsEpochParametersSingle). Pre-registered in docs/trial_log.md #44d.

Why a pair test: Gaia sees a star in two fields of view 106.5 min apart, and often again 6 h later. For any
orbit longer than about a day, transits that close in time must agree. Gaia BH1 shows the failure mode:
its DR4 rv_amplitude_robust (266.7 km/s) comes from one transit at -175.6 km/s that disagrees by 186 km/s
with the transit 0.074 d earlier; its true peak-to-peak is ~135 km/s (El-Badry+2023: K = 66.7 km/s).
Flags are not used to select transits (that BH1 transit has rv_validity_flag False yet sets the summary).

Per star:
  1. pair rejection: transits within 0.3 d that differ by > 5 sigma and > 20 km/s; the one farther from
     the star's median RV is rejected.
  2. epochs: remaining transits within 0.3 d are averaged (independent epochs).
  3. amp_clean = peak-to-peak of epoch RVs; n_hi / n_lo = epochs in the top / bottom 40% of that range
     (a single bad epoch is alone at its end); p_const = chi-square probability of a constant RV.
  4. information only: Lomb-Scargle period (0.5-2000 d), K and mass function of the best sinusoid.
Verdict ORBIT_CANDIDATE if amp_clean >= 40 km/s, n_hi >= 2, n_lo >= 2, n_mid >= 2 (epochs in the middle
60% of the range) and p_const < 1e-10; else ARTEFACT_LIKE.
Output: results/rv_epochs*.csv. Usage: python src/rv_epochs.py [top_n] [rv_top*.csv]
"""
import sys

import numpy as np
import pandas as pd
from astropy.timeseries import LombScargle
from scipy.stats import chi2

import gaia_bulk
from tap import CACHE, RESULTS, save_csv

OUT = CACHE.parent / "rv_epoch"
COLS = ["source_id", "obs_time_rv", "radial_velocity", "radial_velocity_error", "rv_validity_flag", "outlier_status"]
G, MSUN, DAY = 6.674e-11, 1.989e30, 86400.0
PAIR_DT = 0.3  # days


def clean(d):
    """Transits with an RV, minus those > 350 km/s from the median: the same cut DPAC uses for its robust
    statistics (Lobel+2026 §2.4.1). Without it, transits at +-600-1300 km/s set 'amplitudes' of 1000+ km/s
    (#44e: 5492748016027803008, 6033699112598121344)."""
    d = d[d.radial_velocity.notna() & d.radial_velocity_error.notna()]
    d = d[(d.radial_velocity - d.radial_velocity.median()).abs() <= 350]
    return d.sort_values("obs_time_rv").reset_index(drop=True)


def pair_reject(t, v, e):
    bad = np.zeros(len(v), bool)
    med = np.median(v)
    for i in range(len(v)):
        for j in range(i + 1, len(v)):
            if t[j] - t[i] > PAIR_DT:
                break
            dv = abs(v[i] - v[j])
            if dv > 5 * np.hypot(e[i], e[j]) and dv > 20:
                bad[i if abs(v[i] - med) > abs(v[j] - med) else j] = True
    return bad


def epochs(t, v, e):
    groups, cur = [], [0]
    for k in range(1, len(t)):
        if t[k] - t[cur[0]] <= PAIR_DT:
            cur.append(k)
        else:
            groups.append(cur)
            cur = [k]
    groups.append(cur)
    w = [1 / e[g] ** 2 for g in groups]
    return (np.array([t[g].mean() for g in groups]), np.array([np.sum(v[g] * x) / x.sum() for g, x in zip(groups, w)]),
            np.array([1 / np.sqrt(x.sum()) for x in w]))


def stats(d):
    t, v, e = (d[c].to_numpy(float) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
    if len(v) < 8:
        return {"n": len(v), "verdict": "TOO_FEW"}
    bad = pair_reject(t, v, e)
    te, ve, ee = epochs(t[~bad], v[~bad], e[~bad])
    amp = np.ptp(ve)
    # top / bottom 40% of the range, not the median: an eccentric orbit (BH1, e = 0.45) piles its epochs on
    # one side of the median, but still visits both ends of its range more than once
    n_hi, n_lo = int((ve >= ve.max() - 0.4 * amp).sum()), int((ve <= ve.min() + 0.4 * amp).sum())
    # a real orbit also passes through the middle of its range; a pair of bad epochs at one end does not
    # (#44e: TYC 2059-363-1 had 2 epochs near +700 km/s, 43 near 0 and none between)
    n_mid = int(((ve > ve.min() + 0.2 * amp) & (ve < ve.max() - 0.2 * amp)).sum())
    wm = np.sum(ve / ee ** 2) / np.sum(1 / ee ** 2)
    p_const = float(chi2.sf(np.sum(((ve - wm) / ee) ** 2), len(ve) - 1))
    out = {"n": len(v), "n_rejected": int(bad.sum()), "n_epochs": len(ve), "amp_raw": float(np.ptp(v)), "amp_clean": float(amp),
           "n_hi": n_hi, "n_lo": n_lo, "n_mid": n_mid, "p_const": p_const, "span_d": float(te.max() - te.min())}
    if len(ve) >= 6:
        ls = LombScargle(te, ve, ee)
        f, p = ls.autopower(minimum_frequency=1 / 2000, maximum_frequency=1 / 0.5, samples_per_peak=10)
        k = int(np.argmax(p))
        y = ls.model(te, f[k])
        K = float((y.max() - y.min()) / 2)
        out.update({"period_d": float(1 / f[k]), "ls_power": float(p[k]), "K": K,
                    "f_m": (1 / f[k]) * DAY * (K * 1e3) ** 3 / (2 * np.pi * G) / MSUN})
    ok = amp >= 40 and n_hi >= 2 and n_lo >= 2 and n_mid >= 2 and p_const < 1e-10
    out["verdict"] = "ORBIT_CANDIDATE" if ok else "ARTEFACT_LIKE"
    return out


def main(top=30, src="rv_top.csv"):
    t = pd.read_csv(RESULTS / src, dtype={"source_id": "int64"}).head(top)
    got = gaia_bulk.fetch(t.source_id.tolist(), cols=COLS, outdir=OUT, product="rv_single")
    rows = [{"source_id": s, **stats(clean(got[s]))} if s in got else {"source_id": s, "verdict": "NO_EPOCHS"}
            for s in t.source_id]
    r = t.merge(pd.DataFrame(rows), on="source_id", how="left")
    save_csv(r, RESULTS / src.replace("rv_top", "rv_epochs"))
    print(r.verdict.value_counts().to_string())
    cols = ["source_id", "gmag", "abs_g", "bp_rp", "rv_amp", "n", "n_rejected", "n_epochs", "amp_clean", "n_hi", "n_lo", "n_mid",
            "p_const", "period_d", "K", "f_m", "verdict", "simbad_id", "simbad_otype"]
    pd.set_option("display.width", 250)
    print(r[[c for c in cols if c in r]].round(3).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 30, sys.argv[2] if len(sys.argv) > 2 else "rv_top.csv")
