"""Trial #59: does an orbit fitted to Gaia DR4 epoch RVs predict an independent DESI DR1 RV, and does that
depend on G_RVS? Baseline for #55 (Gaia epoch-RV confirmation of dark companions) and #58 (the DESI miss of
3798169910636154368). Pre-registered in docs/trial_log.md #59.

Per star: P, e fixed from the DR4 astrometry-only orbit; gamma, K, omega, phase fitted to the DR4 epoch RVs
(cc_rvtest.fit_fixed grid, then least squares); orbit detected if chi2(const) - chi2(orbit) has p < 1e-4 (3 dof).
100 Monte Carlo refits (bootstrap epochs, P ~ N(P, sigma_P), started from the best fit) give sigma_pred at the
DESI epoch (gaia_time.mjd_to_gaia: MJD - 55197; the first run used MJD - 54797, a bug, stopped before results). DESI RV corrected by +1.0 km/s (DESI - Gaia = -1.0
for constant stars, #58 control). CONSISTENT if |res| < 3 sqrt(sigma_pred^2 + e_DESI^2 + 4.3^2).
Output: results/desi_orbit_check.csv. Usage: python src/desi_orbit_check.py
"""
import numpy as np
import pandas as pd
from scipy.optimize import least_squares
from scipy.stats import chi2

import gaia_bulk
from cc_rvtest import fit_fixed
from gaia_time import mjd_to_gaia
from rv_epochs import COLS, OUT, clean, epochs
from rv_kepler import kepler_E
from tap import DATA, RESULTS, query, save_csv

RNG = np.random.default_rng(59)
OFFSET, SYS = 1.0, 4.3
BANDS = [(0, 12.0, "<=12"), (12.0, 12.5, "12-12.5"), (12.5, 13.0, "12.5-13")]


def model(p, t, P, e):
    g, K, om, ph = p
    E = kepler_E(2 * np.pi * ((t / P + ph) % 1.0), e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return g + K * (np.cos(nu + om) + e * np.cos(om))


def refine(p, t, v, s, P, e):
    # max_nfev: run 1 of #59 stalled for 18 CPU-min on unbounded refits (2026-12-08)
    return least_squares(lambda q: (model(q, t, P, e) - v) / s, p, max_nfev=200).x


def score(t, v, s, P, sP, e, tq, rv, erv, n=50):
    w = 1 / s ** 2
    chi0 = float(np.sum(w * (v - np.sum(w * v) / w.sum()) ** 2))
    chi1, par = fit_fixed(t, v, s, P, e)
    if par is None:
        return {"p_orbit": 1.0}
    p0 = refine(list(par), t, v, s, P, e)
    chi1 = float(np.sum(((model(p0, t, P, e) - v) / s) ** 2))
    pr = float(model(p0, np.array([tq]), P, e)[0])
    draws = []
    for _ in range(n):
        i = RNG.integers(0, len(v), len(v))
        Pd = RNG.normal(P, sP)
        try:
            draws.append(float(model(refine(p0, t[i], v[i], s[i], Pd, e), np.array([tq]), Pd, e)[0]))
        except Exception:
            continue
    sp = float(np.std(draws))
    tol = 3 * np.sqrt(sp ** 2 + erv ** 2 + SYS ** 2)
    res = rv + OFFSET - pr
    curve = model(p0, np.linspace(0, P, 1000, endpoint=False), P, e)
    return {"p_orbit": float(chi2.sf(chi0 - chi1, 3)), "K": abs(p0[1]), "chi2_red": chi1 / max(len(v) - 4, 1),
            "rv_pred": pr, "sig_pred": sp, "res": res, "tol": tol, "consistent": abs(res) < tol,
            "chance": float(np.mean(np.abs(curve - (rv + OFFSET)) < tol))}


def main():
    desi = pd.read_parquet(DATA / "desi_dr1_bright.parquet")
    a = pd.read_parquet(DATA / "dr4_nss_astro.parquet")
    a = a[(a.solution_type == "Orbital") & (a.significance >= 20) & (a.parallax / a.parallax_error >= 20)
          & (a.period > 20) & (a.period < 1500)]
    m = desi.merge(a[["source_id", "period", "period_error", "eccentricity"]], on="source_id")
    print(f"{desi.source_id.nunique()} DESI stars; {m.source_id.nunique()} with a quality DR4 astrometric orbit", flush=True)
    ids = m.source_id.unique().tolist()
    rv = pd.concat([query("SELECT source_id, rv_nb_stat_transits_robust AS n_rv, external_apparent_grvs AS grvs "
                          f"FROM gaiadr4.all_source_rvs WHERE source_id IN ({','.join(map(str, ids[i:i + 1999]))})",
                          name=f"t59_rvs_{i}", timeout=300) for i in range(0, len(ids), 1999)], ignore_index=True)
    m = m.merge(rv, on="source_id")
    m = m[(m.n_rv >= 8) & (m.grvs <= 13.0)]
    cand = set(pd.read_csv(RESULTS / "ns_candidates_new.csv", dtype={"source_id": "int64"}).source_id)
    m["band"] = pd.cut(m.grvs, [b[0] for b in BANDS] + [BANDS[-1][1]], labels=[b[2] for b in BANDS], right=True)
    stars = m.drop_duplicates("source_id")
    pick = pd.concat([g.sample(min(len(g), 60), random_state=59) for _, g in stars.groupby("band", observed=True)])
    pick_ids = set(pick.source_id) | (set(stars.source_id) & cand)
    m = m[m.source_id.isin(pick_ids)]
    print(stars.band.value_counts().to_string(), flush=True)
    print(f"selected {len(pick_ids)} stars ({len(set(stars.source_id) & cand)} are #54c candidates)", flush=True)

    got = gaia_bulk.fetch(sorted(pick_ids), cols=COLS, outdir=OUT, product="rv_single")
    rows = []
    for r in m.itertuples():
        o = {"source_id": r.source_id, "band": r.band, "grvs": r.grvs, "mjd": r.mean_mjd, "rv_desi": r.rv_desi,
             "e_desi": r.e_desi, "period": r.period, "ecc": r.eccentricity, "candidate": r.source_id in cand}
        if r.source_id not in got:
            rows.append({**o, "verdict": "NO_EPOCHS"})
            continue
        d = clean(got[r.source_id])
        t, v, s = (d[c].to_numpy(float) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
        if len(v) >= 2:
            t, v, s = epochs(t, v, s)
        if len(v) < 8:
            rows.append({**o, "n_epochs": len(v), "verdict": "TOO_FEW"})
            continue
        sP = r.period_error if np.isfinite(r.period_error) else 0.0
        x = score(t, v, s, r.period, sP, r.eccentricity, mjd_to_gaia(r.mean_mjd), r.rv_desi, r.e_desi)
        verdict = "NOT_DETECTED" if x["p_orbit"] >= 1e-4 else ("CONSISTENT" if x["consistent"] else "INCONSISTENT")
        rows.append({**o, "n_epochs": len(v), **x, "verdict": verdict})
        print(f"  [{len(rows)}/{len(m)}] {r.source_id} G_RVS {r.grvs:.2f} {verdict} res {x.get('res', np.nan):.1f} "
              f"tol {x.get('tol', np.nan):.1f}", flush=True)
    res = pd.DataFrame(rows)
    save_csv(res, RESULTS / "desi_orbit_check.csv")
    print(pd.crosstab(res.band, res.verdict).to_string())
    sc = res[res.verdict.isin(["CONSISTENT", "INCONSISTENT"]) & ~res.candidate]
    for b in [x[2] for x in BANDS]:
        g = sc[sc.band == b]
        if len(g):
            print(f"G_RVS {b}: {int((g.verdict == 'CONSISTENT').sum())}/{len(g)} CONSISTENT ({(g.verdict == 'CONSISTENT').mean():.0%}); "
                  f"median chance agreement {g.chance.median():.0%}; median |res| {g.res.abs().median():.1f} km/s")
    pd.set_option("display.width", 250)
    print(res[res.candidate].round(2).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
