"""Trial #62: phase-locked RV test of the massive dark-companion candidates (#54c) using the astrometric orbit's
own phase (DR4 t_periastron from J2017.5, found in #61) and argument of periastron.

#55 fitted omega and phase freely (4 parameters), so RV artefacts at G_RVS > 12 could mimic an orbit and the
test had to be limited to G_RVS <= 12. Here the shape and phase come from astrometry:
    v(t) = gamma + K * s(t),   s(t) = cos(nu(t) + omega) + e cos(omega)
with nu(t) from P, e, T_p of the astrometric solution. Only gamma and a signed K are fitted (linear least
squares); the sign absorbs the omega/Omega 180-deg ambiguity of astrometry-only orbits (#61: both signs occur).
sigma_K from the covariance, scaled by sqrt(chi2_red) when chi2_red > 1 (honest about extra RV scatter).

Pre-registered (docs/trial_log.md #62):
  n_epochs >= 8 (rv_epochs.clean, transits within 0.3 d averaged), else TOO_FEW.
  PHASE_DETECTED if |K| / sigma_K >= 5.
  DARK_CONFIRMED if PHASE_DETECTED and 0.7 < |K| / K_pred < 1.3; LUMINOUS if >= 1.3; SMALL if <= 0.7.
  NOT_DETECTED if |K| / sigma_K < 5 (MISMATCH if additionally K_pred > 5 sigma_K: the orbit predicts a signal
  we should have seen).
  Validation: (a) >= 70% of the #55 controls (El-Badry+2024 systems + Gaia BH1, BH2) DARK_CONFIRMED, with no
  G_RVS cut; (b) the phase-locked fit reproduces the free-phase amplitude ratio of #57 for its 40 ordinary
  binaries: Spearman(|K|/K_pred here, R_obs in #57) >= 0.7. (Not "ordinary binaries must look luminous": #57
  showed most have flux ratios ~0.05 and ratios ~1.05, so they look nearly dark by physics.)
Output: results/phase_rvtest.csv. Usage: python src/phase_rvtest.py
"""
import numpy as np
import pandas as pd

import gaia_bulk
from gaia_time import dr4_tperi_to_gaia
from rv_epochs import COLS, OUT, clean, epochs
from rv_kepler import kepler_E
from tap import RESULTS, query, save_csv


def shape(t, P, e, tp, om_deg):
    M = 2 * np.pi * (((t - tp) / P) % 1.0)
    E = kepler_E(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    om = np.radians(om_deg)
    return np.cos(nu + om) + e * np.cos(om)


def fit(t, v, s_err, x):
    w = 1 / s_err ** 2
    X = np.stack([np.ones_like(x), x], 1)
    A = X.T @ (X * w[:, None])
    c = np.linalg.solve(A, X.T @ (w * v))
    chi = float(np.sum(w * (v - X @ c) ** 2))
    red = chi / max(len(v) - 2, 1)
    cov = np.linalg.inv(A) * max(red, 1.0)
    return c[0], c[1], float(np.sqrt(cov[1, 1])), red


def k_pred(r):
    return (2 * np.pi * (r.semi_major_axis / r.parallax) * np.sin(np.radians(r.inclination))
            / (r.period / 365.25 * np.sqrt(1 - r.eccentricity ** 2)) * 4.74047)


def main():
    t = pd.read_csv(RESULTS / "cc_rvtest.csv", dtype={"source_id": "int64"})
    t = t[t.solution_type.eq("Orbital") | t.set.eq("control")]
    base = pd.read_csv(RESULTS / "triple_test.csv", dtype={"source_id": "int64"})
    base = base[base.set == "baseline"][["source_id"]]
    ids = base.source_id.tolist()
    bo = query("SELECT source_id, solution_type, period, eccentricity, inclination, semi_major_axis, parallax, t_periastron, "
               f"arg_periastron FROM gaiadr4.nss_two_body_orbit WHERE solution_type = 'Orbital' AND source_id IN ({','.join(map(str, ids))})",
               name="t62_base_orb", timeout=300)
    bo["set"] = "baseline"
    cols = ["source_id", "set", "solution_type", "period", "eccentricity", "inclination", "semi_major_axis", "parallax",
            "t_periastron", "arg_periastron", "grvs"]
    allt = pd.concat([t[cols], bo.assign(grvs=np.nan)[cols]], ignore_index=True).drop_duplicates("source_id")
    print(allt.set.value_counts().to_string(), flush=True)
    got = gaia_bulk.fetch(allt.source_id.tolist(), cols=COLS, outdir=OUT, product="rv_single")
    rows = []
    for r in allt.itertuples():
        o = {"source_id": r.source_id}
        if r.source_id not in got:
            rows.append({**o, "verdict": "NO_EPOCHS"})
            continue
        d = clean(got[r.source_id])
        tt, vv, ee = (d[c].to_numpy(float) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
        if len(vv) >= 2:
            tt, vv, ee = epochs(tt, vv, ee)
        if len(vv) < 8:
            rows.append({**o, "n_epochs": len(vv), "verdict": "TOO_FEW"})
            continue
        x = shape(tt, r.period, r.eccentricity, dr4_tperi_to_gaia(r.t_periastron), r.arg_periastron)
        g, K, sK, red = fit(tt, vv, ee, x)
        Kp = k_pred(r)
        snr, ratio = abs(K) / sK, abs(K) / Kp
        if snr >= 5:
            v = "DARK_CONFIRMED" if 0.7 < ratio < 1.3 else ("LUMINOUS" if ratio >= 1.3 else "SMALL")
        else:
            v = "MISMATCH" if Kp > 5 * sK else "NOT_DETECTED"
        rows.append({**o, "n_epochs": len(vv), "gamma": g, "K": K, "sK": sK, "snr": snr, "chi2_red": red, "K_pred": Kp,
                     "ratio": ratio, "verdict": v})
    res = allt.merge(pd.DataFrame(rows), on="source_id", how="left")
    save_csv(res, RESULTS / "phase_rvtest.csv")
    print(pd.crosstab(res.set, res.verdict).to_string())
    c = res[(res.set == "control") & res.snr.notna()]
    fa = (c.verdict == "DARK_CONFIRMED").mean()
    t57 = pd.read_csv(RESULTS / "triple_test.csv", dtype={"source_id": "int64"})[["source_id", "R_obs"]]
    b = res[(res.set == "baseline") & res.ratio.notna()].merge(t57, on="source_id").dropna(subset=["R_obs"])
    rho = b.ratio.corr(b.R_obs, method="spearman")
    print(f"VALIDATION (a): {int((c.verdict == 'DARK_CONFIRMED').sum())}/{len(c)} controls DARK_CONFIRMED -> {'PASS' if fa >= 0.7 else 'FAIL'}")
    print(f"VALIDATION (b): Spearman(phase-locked ratio, #57 free-phase R_obs) = {rho:.2f} (n={len(b)}; median "
          f"{b.ratio.median():.2f} vs {b.R_obs.median():.2f}) -> {'PASS' if rho >= 0.7 else 'FAIL'}")
    cand = res[res.set == "candidate"]
    for lo, hi in [(0, 12), (12, 12.5), (12.5, 13.5)]:
        g = cand[(cand.grvs > lo) & (cand.grvs <= hi) & cand.snr.notna()]
        print(f"candidates G_RVS {lo}-{hi}: {len(g)} with epochs; " + ", ".join(f"{k} {v}" for k, v in g.verdict.value_counts().items()))
    pd.set_option("display.width", 250)
    dc = cand[cand.verdict == "DARK_CONFIRMED"].sort_values("snr", ascending=False)
    print(dc[["source_id", "period", "eccentricity", "grvs", "n_epochs", "K", "sK", "snr", "K_pred", "ratio", "chi2_red"]]
          .round(2).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
