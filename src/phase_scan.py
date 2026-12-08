"""Trial #64: the #62 phase-locked RV test applied to a new population: the WD-like dark-companion candidates of
#54 (M2_dark > M1, M2_dark < 1.3 Msun, main-sequence primaries). Same model, same thresholds, same code
(phase_rvtest.shape/fit/k_pred); only the target list changes.

Why it discriminates: for M2 > M1 a normal-star companion would be brighter than the primary, so its light
would push |K|/K_pred far above 1 (#57: ratio = f/|f - beta|). A ratio near 1 at snr >= 5 means the Gaia RVs
follow the astrometric orbit's own phase and shape with the amplitude of a dark companion.

Pre-registered (docs/trial_log.md #64), before any epoch of these stars was read:
  population: astro_triage WD_LIKE, solution_type Orbital (astrometry only, so RVs are independent), G <= 14.5,
  main-sequence CMD cut M_G > 4 (BP-RP) - 1.5 and P < 1500 d (#54b rules).
  verdicts exactly as #62 (>= 8 epochs; snr >= 5; DARK_CONFIRMED 0.7 < ratio < 1.3).
  look-elsewhere: phase_null.py with Bonferroni over every star with >= 8 epochs here.
Output: results/phase_wd.csv. Usage: python src/phase_scan.py [gmax]
"""
import sys

import numpy as np
import pandas as pd

import gaia_bulk
from gaia_time import dr4_tperi_to_gaia
from phase_rvtest import fit, k_pred, shape
from rv_epochs import COLS, OUT, clean, epochs
from astro_triage import m2_dark
from tap import DATA, RESULTS, query, save_csv

ORB = "source_id, period, eccentricity, inclination, semi_major_axis, parallax, t_periastron, arg_periastron"


def targets(gmax):
    t = pd.read_csv(RESULTS / "astro_triage.csv", dtype={"source_id": "int64"}, low_memory=False)
    t = t[(t.cls == "WD_LIKE") & (t.solution_type == "Orbital") & (t.gmag <= gmax)
          & (t.abs_g > 4 * t.bp_rp - 1.5) & (t.period < 1500)]
    ids = t.source_id.tolist()
    orb = []
    for i in range(0, len(ids), 1999):  # 1999: tap.query treats exactly 2,000 rows as a row cap
        orb.append(query(f"SELECT {ORB} FROM gaiadr4.nss_two_body_orbit WHERE solution_type = 'Orbital' "
                         f"AND source_id IN ({','.join(map(str, ids[i:i + 1999]))})", name=f"t64_orb_{gmax}_{i}", timeout=600))
    o = pd.concat(orb, ignore_index=True).drop_duplicates("source_id")
    keep = ["source_id", "gmag", "abs_g", "bp_rp", "ruwe", "m1_used", "M2_dark", "m2_dpac", "m2_dpac_lower", "fluxratio", "significance"]
    return o.merge(t[keep], on="source_id", how="inner").assign(set="candidate")


def targets_giants(gmax):
    """#67: evolved primaries (M_G <= 2.5) whose astrometric dark-companion mass exceeds the primary's. A
    main-sequence companion heavier than a giant would have evolved first, so it would now be a white dwarf,
    neutron star or black hole; the phase-locked RVs test whether the orbit and the dark amplitude are real."""
    t = pd.read_csv(RESULTS / "astro_shortlist.csv", dtype={"source_id": "int64"}, low_memory=False)
    t = t[(t.abs_g <= 2.5) & (t.solution_type == "Orbital") & (t.gmag <= gmax) & (t.period < 1500)
          & (t.M2_dark > t.m1_used)]
    ids = t.source_id.tolist()
    o = pd.concat([query(f"SELECT {ORB} FROM gaiadr4.nss_two_body_orbit WHERE solution_type = 'Orbital' "
                         f"AND source_id IN ({','.join(map(str, ids[i:i + 1999]))})", name=f"t67_orb_{gmax}_{i}", timeout=600)
                   for i in range(0, len(ids), 1999)], ignore_index=True).drop_duplicates("source_id")
    keep = ["source_id", "gmag", "abs_g", "bp_rp", "ruwe", "m1_used", "M2_dark", "m2_dpac", "m2_dpac_lower", "fluxratio", "significance"]
    return o.merge(t[keep], on="source_id", how="inner").assign(set="candidate")


def targets_massive(gmax):
    """#68: massive primaries (DPAC m1 1.5-3 Msun, excluded from #54) with M2_dark > m1: a dark companion
    heavier than an A/late-B star is a neutron star or black hole if real (or an inner pair)."""
    a = pd.read_parquet(DATA / "dr4_nss_astro.parquet")
    m = pd.read_parquet(DATA / "dr4_nss_masses.parquet").drop_duplicates("source_id")[
        ["source_id", "m1", "m2", "m2_lower", "fluxratio"]].rename(columns={"m2": "m2_dpac", "m2_lower": "m2_dpac_lower"})
    q = a[(a.significance >= 20) & (a.parallax / a.parallax_error >= 20) & (a.period < 1500)
          & (a.solution_type == "Orbital")].merge(m, on="source_id")
    q = q[(q.m1 > 1.5) & (q.m1 <= 3.0)].copy()
    q["m1_used"] = q.m1
    q["M2_dark"] = m2_dark((q.semi_major_axis / q.parallax) ** 3 / (q.period / 365.25) ** 2, q.m1)
    q = q[q.M2_dark > q.m1]
    ids = q.source_id.tolist()
    ph = pd.concat([query("SELECT source_id, phot_g_mean_mag AS gmag, bp_rp, ruwe FROM gaiadr4.gaia_source WHERE source_id IN ("
                          + ",".join(map(str, ids[i:i + 1999])) + ")", name=f"t68_phot_{i}") for i in range(0, len(ids), 1999)])
    q = q.merge(ph, on="source_id")
    q["abs_g"] = q.gmag + 5 * np.log10(q.parallax / 100)
    q = q[q.gmag <= gmax]
    ids = q.source_id.tolist()
    o = pd.concat([query(f"SELECT {ORB} FROM gaiadr4.nss_two_body_orbit WHERE solution_type = 'Orbital' "
                         f"AND source_id IN ({','.join(map(str, ids[i:i + 1999]))})", name=f"t68_orb_{gmax}_{i}", timeout=600)
                   for i in range(0, len(ids), 1999)], ignore_index=True).drop_duplicates("source_id")
    keep = ["source_id", "gmag", "abs_g", "bp_rp", "ruwe", "m1_used", "M2_dark", "m2_dpac", "m2_dpac_lower", "fluxratio", "significance"]
    return o.merge(q[keep], on="source_id", how="inner").assign(set="candidate")


def main(gmax=14.5, giants=False, massive=False):
    allt = targets_massive(gmax) if massive else (targets_giants(gmax) if giants else targets(gmax))
    out = RESULTS / ("phase_massive.csv" if massive else ("phase_giants.csv" if giants else "phase_wd.csv"))
    print(f"targets: {len(allt)} (G <= {gmax})", flush=True)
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
    save_csv(res, out)
    print(res.verdict.value_counts().to_string())
    pd.set_option("display.width", 250)
    dc = res[res.verdict == "DARK_CONFIRMED"].sort_values("snr", ascending=False)
    print(dc[["source_id", "period", "eccentricity", "gmag", "n_epochs", "m1_used", "M2_dark", "K", "snr", "ratio", "chi2_red"]]
          .round(2).head(60).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    main(float(a[0]) if a else 14.5, giants="--giants" in sys.argv, massive="--massive" in sys.argv)
