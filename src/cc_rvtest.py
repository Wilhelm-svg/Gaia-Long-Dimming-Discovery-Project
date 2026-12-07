"""Trial #55: do Gaia's own epoch RVs confirm the astrometric orbits of the 584 new massive compact-companion
candidates (#54c), and is the companion dark?

Idea copied from El-Badry+2024 (2405.00089), who validated DR3 astrometric NS candidates with multi-epoch RVs,
using DR4's own RVS epoch velocities, which are independent of the astrometry.
For a dark companion the photocentre orbit is the primary's orbit, so the astrometry predicts the primary's RV
semi-amplitude with no free parameter:
    K_pred = 2 pi (alpha / parallax) sin(i) / (P_yr sqrt(1 - e^2)) * 4.74047 km/s
A luminous companion shrinks the photocentre orbit, so K_obs / K_pred > 1. A spurious astrometric orbit gives
no RV signal at that period.
Fit: P and e fixed from the astrometry; grid over omega (36) and periastron phase (48); (gamma, K) linear.
Pre-registered (docs/trial_log.md #55):
  n_epochs >= 8 (transits within 0.3 d averaged, rv_epochs.clean outlier cut), else TOO_FEW.
  RV_DETECTED if chi2(constant) - chi2(orbit) has p < 1e-4 for 3 extra parameters.
  DARK_CONSISTENT if RV_DETECTED and 0.7 < K_obs/K_pred < 1.3; LUMINOUS_HINT if ratio >= 1.3;
  MISMATCH if ratio <= 0.7, or not detected although K_pred > 5 x the median epoch error.
  Validation: >= 70% of the positive controls (El-Badry+2024 systems recovered in #54c, Gaia BH1, BH2) with
  enough epochs must be DARK_CONSISTENT.
Output: results/cc_rvtest.csv. Usage: python src/cc_rvtest.py
"""
import numpy as np
import pandas as pd
from scipy.stats import chi2

import gaia_bulk
from rv_epochs import COLS, OUT, clean, epochs
from rv_kepler import kepler_E
from tap import DATA, RESULTS, query, save_csv

OMEGAS = np.linspace(0, 2 * np.pi, 36, endpoint=False)
PHASES = np.linspace(0, 1, 48, endpoint=False)
J2016 = 2739.375  # DR4 t_periastron is days from J2017.5 (not J2016.0 as first assumed; #61); name kept


def fit_fixed(t, v, e_rv, P, ecc):
    w = 1 / e_rv ** 2
    best = (np.inf, None)
    for ph in PHASES:
        M = 2 * np.pi * ((t / P + ph) % 1.0)
        E = kepler_E(M, ecc)
        nu = 2 * np.arctan2(np.sqrt(1 + ecc) * np.sin(E / 2), np.sqrt(1 - ecc) * np.cos(E / 2))
        for om in OMEGAS:
            x = np.cos(nu + om) + ecc * np.cos(om)
            X = np.stack([np.ones_like(x), x], 1)
            A = X.T @ (X * w[:, None])
            c = np.linalg.solve(A, X.T @ (w * v))
            chi = float(np.sum(w * (v - X @ c) ** 2))
            if chi < best[0] and c[1] > 0:
                best = (chi, (c[0], c[1], om, ph))
    return best


def main():
    new = pd.read_csv(RESULTS / "ns_candidates_new.csv", dtype={"source_id": "int64"})
    ids = pd.read_csv(RESULTS / "dr3_cc_ids.csv", dtype={"source_id": "int64"})
    vet = pd.read_csv(RESULTS / "astro_vet.csv", dtype={"source_id": "int64"})
    eb = set(ids[ids.refs.str.contains("2405.00089")].source_id) & set(vet[vet.cls == "NS_CANDIDATE"].source_id)
    ctrl = sorted(eb | {4373465352415301632, 5870569352746779008})
    targets = pd.DataFrame({"source_id": list(new.source_id) + ctrl,
                            "set": ["candidate"] * len(new) + ["control"] * len(ctrl)}).drop_duplicates("source_id")
    print(f"{(targets.set == 'candidate').sum()} candidates, {(targets.set == 'control').sum()} controls", flush=True)

    s = set(targets.source_id)
    orb = gaia_bulk.scan("NssTwoBodyOrbit", ["source_id", "solution_type", "period", "eccentricity", "inclination",
                                             "semi_major_axis", "parallax", "t_periastron", "arg_periastron", "significance"],
                         lambda d: d.source_id.isin(s) & d.solution_type.isin(["Orbital", "AstroSpectroSB1"]),
                         "cc55_orbits", workers=32)
    orb = orb.sort_values("significance", ascending=False).drop_duplicates("source_id")
    t = targets.merge(orb, on="source_id", how="inner")
    print(f"orbits for {len(t)}", flush=True)

    summ = []
    idl = t.source_id.tolist()
    for i in range(0, len(idl), 1999):
        summ.append(query("SELECT source_id, rv_nb_stat_transits_robust AS n_rv, external_apparent_grvs AS grvs "
                          f"FROM gaiadr4.all_source_rvs WHERE source_id IN ({','.join(map(str, idl[i:i + 1999]))})",
                          name=f"cc55_rvsum_{i}", timeout=300))
    summ = pd.concat(summ, ignore_index=True)
    t = t.merge(summ, on="source_id", how="left")
    want = t[t.n_rv >= 8]
    print(f"{t.n_rv.notna().sum()} have DR4 RV summaries; {len(want)} with >= 8 transits: epochs fetched", flush=True)
    got = gaia_bulk.fetch(want.source_id.tolist(), cols=COLS, outdir=OUT, product="rv_single")

    rows = []
    for r in want.itertuples():
        out = {"source_id": r.source_id}
        if r.source_id not in got:
            rows.append({**out, "verdict": "NO_EPOCHS"})
            continue
        d = clean(got[r.source_id])
        tt, vv, ee = (d[c].to_numpy(float) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
        if len(vv) >= 2:
            tt, vv, ee = epochs(tt, vv, ee)
        if len(vv) < 8:
            rows.append({**out, "n_epochs": len(vv), "verdict": "TOO_FEW"})
            continue
        w = 1 / ee ** 2
        chi0 = float(np.sum(w * (vv - np.sum(w * vv) / w.sum()) ** 2))
        chi1, par = fit_fixed(tt, vv, ee, r.period, r.eccentricity)
        p = float(chi2.sf(chi0 - chi1, 3))
        K_pred = (2 * np.pi * (r.semi_major_axis / r.parallax) * np.sin(np.radians(r.inclination))
                  / (r.period / 365.25 * np.sqrt(1 - r.eccentricity ** 2)) * 4.74047)
        K = par[1] if par else np.nan
        ratio = K / K_pred
        det = p < 1e-4
        if det and 0.7 < ratio < 1.3:
            v = "DARK_CONSISTENT"
        elif det and ratio >= 1.3:
            v = "LUMINOUS_HINT"
        elif (det and ratio <= 0.7) or (not det and K_pred > 5 * np.median(ee)):
            v = "MISMATCH"
        else:
            v = "UNDETERMINED"
        # secondary, descriptive: fitted periastron time vs astrometric (mod P)
        tp_fit = -par[3] * r.period if par else np.nan
        dphase = ((tp_fit - (r.t_periastron + J2016)) / r.period + 0.5) % 1 - 0.5 if par else np.nan
        rows.append({**out, "n_epochs": len(vv), "med_err": float(np.median(ee)), "chi2_red": chi1 / max(len(vv) - 4, 1),
                     "p_orbit": p, "K_obs": K, "K_pred": K_pred, "K_ratio": ratio, "dphase_peri": dphase, "verdict": v})
    res = t.merge(pd.DataFrame(rows), on="source_id", how="left")
    res["verdict"] = res.verdict.fillna("NO_RV")
    save_csv(res, RESULTS / "cc_rvtest.csv")
    print(pd.crosstab(res.set, res.verdict).to_string())
    c = res[(res.set == "control") & ~res.verdict.isin(["NO_RV", "NO_EPOCHS", "TOO_FEW"])]
    frac = (c.verdict == "DARK_CONSISTENT").mean() if len(c) else np.nan
    print(f"VALIDATION: {int((c.verdict == 'DARK_CONSISTENT').sum())}/{len(c)} controls DARK_CONSISTENT "
          f"({'PASS' if frac >= 0.7 else 'FAIL'})")
    pd.set_option("display.width", 250)
    cols = ["source_id", "set", "period", "eccentricity", "inclination", "grvs", "n_epochs", "med_err", "K_obs", "K_pred",
            "K_ratio", "p_orbit", "chi2_red", "dphase_peri", "verdict"]
    print(res[res.n_epochs.notna()].sort_values(["set", "verdict"])[cols].round(3).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
