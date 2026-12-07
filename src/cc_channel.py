"""Trial #53: do Gaia's own epoch RVs support the DR4 ellipsoidal compact-companion candidates?

DR4 VariCompactCompanion (bulk CDN, 6,224 sources) gives, for ellipsoidal variables, the orbital period P, the
time of minimum light t0 (a conjunction) and a photometric minimum mass ratio (mmr; Gomel+2023 method). An mmr
above 1 means the unseen companion would outweigh the visible star: a compact-object candidate. Lessons from
DR3: Nagarajan+2023 (14 best DR3 candidates, 2-10 spectra each) found M2,min <= 0.5 Msun in every case
(unequal-mass contact binaries with spots); Rowan+2024 found high-f(M) ellipsoidals that are stripped-star
impostors. So the photometric mmr alone is not trusted here.

Test (no new period search, so no look-elsewhere over periods): fold each star's DR4 transit RVs at the
photometric P and fit v = gamma + A sin(phi) + B cos(phi), phi = 2 pi (t - t0) / P. K = hypot(A, B).
 - Transit-level RVs are used (no 0.3-d pair rejection or epoch averaging: P is often < 1 d, so transits
   106 min apart can genuinely differ); only the 350 km/s outlier cut of rv_epochs.clean().
 - Significance by permutation: 1,000 shuffles of the RVs over the times give p_perm for K.
 - Phase check: for a real orbit the RV is zero (relative to gamma) at conjunction t0, so B ~ 0: the phase
   offset theta = atan2(B, A) must be within 30 deg of 0 or 180 deg.
 - q_min_rv from the mass function with M1 from M_G (rv_rank.m1_from_mg; rough, main-sequence).
Epoch RVs are read only for stars whose DR4 RV summary varies (rv_chisq_pvalue < 1e-3): ~18 MB per star.
Pre-registered (docs/trial_log.md #53): RV_DETECTED if n >= 10, p_perm < 0.001 and the phase check passes.
COMPACT_SUPPORTED if RV_DETECTED and q_min_rv >= 1. Population result: fraction of mmr_1sigma > 1 stars that
are COMPACT_SUPPORTED, against the fraction of mmr_1sigma < 1 stars (a contact-binary population predicts both
low). Output: results/cc_rv.csv. Usage: python src/cc_channel.py [gmax]
"""
import io
import sys

import numpy as np
import pandas as pd
import requests

import gaia_bulk
from rv_epochs import COLS, OUT, clean
from rv_rank import m1_from_mg
from tap import DATA, RESULTS, save_csv

G, MSUN, DAY = 6.674e-11, 1.989e30, 86400.0
RNG = np.random.default_rng(53)


def fold_fit(t, v, e, P, t0):
    phi = 2 * np.pi * (t - t0) / P
    X = np.stack([np.ones_like(t), np.sin(phi), np.cos(phi)], 1) / e[:, None]
    c, *_ = np.linalg.lstsq(X, v / e, rcond=None)
    return c


def test_star(d, P, t0, n_perm=1000):
    t, v, e = (d[c].to_numpy(float) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
    if len(v) < 10:
        return {"n": len(v)}
    c = fold_fit(t, v, e, P, t0)
    K = float(np.hypot(c[1], c[2]))
    null = np.array([np.hypot(*fold_fit(t, RNG.permutation(v), e, P, t0)[1:]) for _ in range(n_perm)])
    theta = float(np.degrees(np.arctan2(c[2], c[1])))
    off = min(abs(theta), 180 - abs(theta))  # distance from 0 or 180 deg
    res = v - (c[0] + c[1] * np.sin(2 * np.pi * (t - t0) / P) + c[2] * np.cos(2 * np.pi * (t - t0) / P))
    return {"n": len(v), "K": K, "p_perm": float((np.sum(null >= K) + 1) / (n_perm + 1)), "theta_deg": theta,
            "phase_off_deg": off, "rv_sd": float(np.std(v)), "med_err": float(np.median(e)),
            "chi2_red": float(np.sum((res / e) ** 2) / max(len(v) - 3, 1)), "span_d": float(t.max() - t.min())}


def ari(q):
    """ARI answers 503 'TAP service too busy' under load (2026-12-07): wait 30, 60, 120, 240 s between tries."""
    import time
    for k in range(5):
        if k:
            time.sleep(30 * 2 ** (k - 1))
        try:
            r = requests.post("https://gaia.ari.uni-heidelberg.de/tap/sync",
                              data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=300)
            if r.status_code == 200:
                return pd.read_csv(io.StringIO(r.text))
            last = f"HTTP {r.status_code}"
        except Exception as ex:
            last = str(ex)[:100]
    raise RuntimeError(last)


STATS = """SELECT g.source_id, g.ra, g.dec, g.parallax, g.parallax_over_error, g.bp_rp, g.phot_g_mean_mag, g.ruwe,
  r.external_apparent_grvs AS grvs, r.rv_nb_stat_transits_robust AS n_rv, r.rv_amplitude_robust AS rv_amp,
  r.rv_chisq_pvalue AS rv_p, r.fraction_double_lined AS f_dl, f.non_single_star AS nss
FROM gaiadr4.gaia_source AS g
LEFT JOIN gaiadr4.all_source_rvs AS r ON r.source_id = g.source_id
LEFT JOIN gaiadr4.all_source_flags AS f ON f.source_id = g.source_id
WHERE g.source_id IN ({ids})"""


def main(gmax=14.5):
    cc = pd.read_parquet(DATA / "VariCompactCompanion.parquet")
    s = cc[cc.model_mean_g < gmax].copy()
    print(f"{len(cc)} DR4 compact-companion candidates; {len(s)} with G < {gmax}", flush=True)
    # progressive filtering: epoch-RV row groups cost ~18 MB and ~20 s per star (first try), so read epochs
    # only for stars whose DR4 summary says the RV varies (rv_chisq_pvalue < 1e-3); a constant RV cannot
    # support a massive companion, and those stars stay in the denominators as not detected
    st = ari(STATS.format(ids=",".join(map(str, s.source_id))))
    s = s.merge(st, on="source_id", how="left")
    var = s[(s.rv_p < 1e-3) & (s.n_rv >= 10)]
    print(f"{s.n_rv.notna().sum()} have DR4 RV summaries; {len(var)} RV-variable (p < 1e-3, >= 10 transits): epochs fetched",
          flush=True)
    got = gaia_bulk.fetch(var.source_id.tolist(), cols=COLS, outdir=OUT, product="rv_single")
    rows = []
    for r in var.itertuples():
        if r.source_id in got:
            rows.append({"source_id": r.source_id, **test_star(clean(got[r.source_id]), r.period, r.t0_g)})
    t = s.merge(pd.DataFrame(rows), on="source_id", how="left")
    t = t[t.n_rv.notna()].copy()  # denominators: stars with a DR4 RV summary
    mg = t.phot_g_mean_mag + 5 * np.log10(t.parallax.clip(lower=1e-3) / 100)
    t["abs_g"] = np.where(t.parallax_over_error > 5, mg, np.nan)
    t["m1"] = m1_from_mg(t.abs_g)
    ids = ",".join(map(str, t.source_id))
    try:
        d3 = ari(f"SELECT source_id, mod_min_mass_ratio AS mmr_dr3 FROM gaiadr3.vari_compact_companion WHERE source_id IN ({ids})")
        t = t.merge(d3, on="source_id", how="left")
        t["in_dr3"] = t.mmr_dr3.notna()
    except RuntimeError as ex:
        print("DR3 compact-companion lookup ERROR:", ex)
        t["in_dr3"] = "ERROR"
    m1 = t.m1.fillna(1.0)
    fm = t.period * DAY * (t.K * 1e3) ** 3 / (2 * np.pi * G) / MSUN
    t["f_m"] = fm
    q = np.full(len(t), 0.5)
    for _ in range(80):  # f(M) / M1 = q^3 / (1 + q)^2, sin i = 1
        q = ((fm / m1) * (1 + q) ** 2) ** (1 / 3)
    t["q_min_rv"] = q
    t["rv_detected"] = (t.n >= 10) & (t.p_perm < 0.001) & (t.phase_off_deg < 30)
    t["rv_detected"] = t.rv_detected.fillna(False).astype(bool)
    t["compact_supported"] = t.rv_detected & (t.q_min_rv >= 1)
    save_csv(t, RESULTS / "cc_rv.csv")
    hi = t.mod_min_mass_ratio_one_sigma > 1
    for name, m in [("mmr_1sigma > 1", hi), ("mmr_1sigma <= 1", ~hi)]:
        x = t[m]
        print(f"{name}: {len(x)} stars, RV_DETECTED {int(x.rv_detected.sum())}, COMPACT_SUPPORTED {int(x.compact_supported.sum())}")
    print("phase offsets of significant K (p < 0.001), 0-90 deg; uniform if the K are not orbital:")
    print(np.histogram(t.phase_off_deg[t.p_perm < 0.001], bins=[0, 15, 30, 45, 60, 75, 90])[0])
    pd.set_option("display.width", 250)
    cols = ["source_id", "period", "model_mean_g", "grvs", "mod_min_mass_ratio_one_sigma", "f_dl", "nss", "n", "K", "p_perm",
            "phase_off_deg", "chi2_red", "m1", "f_m", "q_min_rv", "in_dr3", "rv_detected", "compact_supported"]
    print(t.sort_values("q_min_rv", ascending=False)[[c for c in cols if c in t]].head(40).round(3).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 14.5)
