"""Trial #44h: Keplerian orbits for the 18 RV orbit candidates (results/rv_candidates_checked.csv) from their
DR4 epoch RVs (data/rv_epoch/, cleaned exactly as in rv_epochs.py).

Method (the linear trick of The Joker, Price-Whelan+2017, done by brute force): for fixed period P,
eccentricity e and time of periastron, v(t) = c0 + A cos(nu) + B sin(nu) is linear in (c0, A, B), so each grid
point is one weighted least-squares solve. Grid: frequency 1/2000-1/0.5 d^-1 at 1/(4 span) spacing,
e = 0..0.8, 16 periastron phases. The best grid point is then refined with scipy least_squares.

Complexity must earn its place: the eccentric orbit (6 parameters) is adopted over the circular one (4) only
if it lowers BIC by > 10. Errors are rescaled by sqrt(chi2_red) of the adopted fit when chi2_red > 1, before
the alias test. Period ALIASED if another peak more than 5% away in period is within delta chi2 < 10 of the best.

Pre-registered validation (docs/trial_log.md #44h): for the 4 stars with DR3 SB1 orbits, P within 1% and
e within 0.1 of DR3 for at least 3 of 4.
Output: results/rv_kepler.csv. Usage: python src/rv_kepler.py
"""
import io

import numpy as np
import pandas as pd
import requests
from scipy.optimize import brentq, least_squares

from rv_epochs import OUT, clean, epochs, pair_reject
from tap import RESULTS, save_csv

G, MSUN, DAY = 6.674e-11, 1.989e30, 86400.0
ES = np.linspace(0, 0.8, 9)
PHASES = np.linspace(0, 1, 16, endpoint=False)


def kepler_E(M, e):
    E = M + e * np.sin(M)
    for _ in range(12):  # Newton from M + e sin M converges in < 10 steps for e <= 0.8
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def nu_of(t, P, e, tp):
    M = 2 * np.pi * (((t - tp) / P) % 1.0)
    E = kepler_E(M, e)
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))


def grid(t, v, ee, freqs, es):
    """chi2[f] minimised over e in es and periastron phase; returns chi2 per frequency and best (e, phase)."""
    w = 1 / ee ** 2
    best = np.full(len(freqs), np.inf)
    arg = np.zeros((len(freqs), 2))
    for e in es:
        for ph in (PHASES if e > 0 else [0.0]):  # circular: the phase is absorbed by (A, B)
            M = 2 * np.pi * ((np.outer(freqs, t) + ph) % 1.0)
            E = kepler_E(M, e)
            nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
            C, S = np.cos(nu), np.sin(nu)
            # normal equations of v = c0 + A cos(nu) + B sin(nu) from weighted sums (no (nf, n, 3) arrays)
            sc, ss, scc, sss, scs = C @ w, S @ w, (C * C) @ w, (S * S) @ w, (C * S) @ w
            A = np.empty((len(freqs), 3, 3))
            A[:, 0, 0] = w.sum()
            A[:, 0, 1] = A[:, 1, 0] = sc
            A[:, 0, 2] = A[:, 2, 0] = ss
            A[:, 1, 1], A[:, 2, 2] = scc, sss
            A[:, 1, 2] = A[:, 2, 1] = scs
            A += 1e-9 * np.eye(3)
            b = np.stack([np.full(len(freqs), w @ v), C @ (w * v), S @ (w * v)], -1)
            c = np.linalg.solve(A, b[..., None])[..., 0]
            chi = w @ v ** 2 - np.sum(b * c, 1)  # chi2 at the least-squares solution
            m = chi < best
            best[m] = chi[m]
            arg[m] = (e, ph)
    return best, arg


def model(p, t):
    P, e, tp, K, om, g = p
    return g + K * (np.cos(nu_of(t, P, e, tp) + om) + e * np.cos(om))


def refine(t, v, ee, f, e, ph, circular):
    P = 1 / f
    tp = -ph * P  # M = 2 pi (f t + ph) = 2 pi (t - tp) / P
    nu = nu_of(t, P, e, tp)
    X = np.stack([np.ones_like(nu), np.cos(nu), np.sin(nu)], -1)
    c = np.linalg.lstsq(X / ee[:, None], v / ee, rcond=None)[0]
    K, om = np.hypot(c[1], c[2]), np.arctan2(-c[2], c[1])
    p0 = [P, e, tp, K, om, c[0] - K * e * np.cos(om)]
    if circular:
        fun = lambda q: (model([q[0], 0.0, q[1], q[2], 0.0, q[3]], t) - v) / ee
        s = least_squares(fun, [P, tp - om / (2 * np.pi) * P, K, p0[5]], x_scale="jac")
        q = s.x
        p = [q[0], 0.0, q[1], abs(q[2]), 0.0 if q[2] > 0 else np.pi, q[3]]
    else:
        lo = [P * 0.9, 0.0, -np.inf, 0, -np.inf, -np.inf]
        hi = [P * 1.1, 0.95, np.inf, np.inf, np.inf, np.inf]
        p0[1] = min(max(p0[1], 1e-3), 0.94)
        s = least_squares(lambda q: (model(q, t) - v) / ee, p0, bounds=(lo, hi), x_scale="jac")
        p = list(s.x)
    return p, float(np.sum(((model(p, t) - v) / ee) ** 2))


def m2_min(fm, m1):
    if not np.isfinite(m1) or fm <= 0:
        return np.nan
    return brentq(lambda m2: m2 ** 3 / (m1 + m2) ** 2 - fm, 1e-4, 1e3)


def fit(d, m1):
    t, v, e = (d[c].to_numpy(float) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
    bad = pair_reject(t, v, e)
    t, v, ee = epochs(t[~bad], v[~bad], e[~bad])
    n, span = len(t), t.max() - t.min()
    freqs = np.arange(1 / 2000, 1 / 0.5, 1 / (4 * span))  # peak width ~1/span; least_squares refines
    chi_c, arg_c = grid(t, v, ee, freqs, [0.0])
    chi_k, arg_k = grid(t, v, ee, freqs, ES)
    pc, xc = refine(t, v, ee, freqs[np.argmin(chi_c)], 0.0, arg_c[np.argmin(chi_c), 1], True)
    i = int(np.argmin(chi_k))
    pk, xk = refine(t, v, ee, freqs[i], *arg_k[i], False)
    bic_c, bic_k = xc + 4 * np.log(n), xk + 6 * np.log(n)
    ecc = bic_c - bic_k > 10
    p, x, chi = (pk, xk, chi_k) if ecc else (pc, xc, chi_c)
    red = x / max(n - (6 if ecc else 4), 1)
    s = max(red, 1.0)
    # alias test on the adopted family's periodogram, errors rescaled
    P = p[0]
    far = np.abs(1 / freqs - P) / P > 0.05
    d2 = (chi[far].min() - chi.min()) / s if far.any() else np.inf
    P2 = 1 / freqs[far][np.argmin(chi[far])] if far.any() else np.nan
    K, ecc_v = p[3], p[1]
    fm = P * DAY * (K * 1e3) ** 3 * (1 - ecc_v ** 2) ** 1.5 / (2 * np.pi * G) / MSUN
    return {"n_epochs": n, "span_d": span, "model": "eccentric" if ecc else "circular", "P": P, "e": ecc_v, "K": K,
            "omega_deg": np.degrees(p[4]) % 360, "gamma": p[5], "chi2_red": red, "dBIC_circ_minus_ecc": bic_c - bic_k,
            "P_alt": P2, "dchi2_alt": d2, "period_status": "ALIASED" if d2 < 10 else "UNIQUE", "f_m": fm,
            "m1": m1, "m2_min": m2_min(fm, m1)}


def dr3_orbits(ids):
    q = ("SELECT source_id, period AS P_dr3, period_error AS eP_dr3, eccentricity AS e_dr3, semi_amplitude_primary AS K_dr3 "
         f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({','.join(map(str, ids))})")
    r = requests.post("https://gaia.ari.uni-heidelberg.de/tap/sync",
                      data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=180)
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text))


def main():
    c = pd.read_csv(RESULTS / "rv_candidates_checked.csv", dtype={"source_id": "int64"})
    rows = []
    for s in c.itertuples():
        d = clean(pd.read_parquet(OUT / f"{s.source_id}.parquet"))
        rows.append({"source_id": s.source_id, "name": s.simbad_id, "status": s.status, **fit(d, s.m1)})
        print(rows[-1]["source_id"], rows[-1]["model"], round(rows[-1]["P"], 3), round(rows[-1]["e"], 2), flush=True)
    r = pd.DataFrame(rows)
    try:
        r = r.merge(dr3_orbits(c.source_id[c.dr3_nss.astype(bool)].tolist()), on="source_id", how="left")
    except Exception as e:
        print("DR3 orbit lookup failed:", str(e)[:120])
    save_csv(r, RESULTS / "rv_kepler.csv")
    pd.set_option("display.width", 260)
    print(r.round(3).to_string(index=False))
    if "P_dr3" in r:
        k = r[r.P_dr3.notna()]
        ok = ((k.P / k.P_dr3 - 1).abs() < 0.01) & ((k.e - k.e_dr3).abs() < 0.1)
        print(f"VALIDATION: {int(ok.sum())}/{len(k)} DR3 SB1 orbits recovered (P within 1%, e within 0.1); "
              f"{'PASS' if ok.sum() >= 3 else 'FAIL'}")
    print("DONE")


if __name__ == "__main__":
    main()
