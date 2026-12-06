"""Track D analysis: H-alpha excursions in epoch RP spectra of ultracool dwarfs (pre-registered in trial_log #20).

Steps:
 1. Clean: EW and uncertainty present, flags_espucd <= 3.
 2. Calibrate: per-source median EW; per-epoch z = (EW - median) / sqrt(unc^2 + s0^2), s0 chosen so that
    the pooled robust SD (MAD) of z is 1. Report robust SD per RP-magnitude bin to check calibration.
 3. Excursions: z <= -5 (extra emission). z >= +5 (extra absorption, not physical for UCDs per DPAC doc)
    is the artefact null: its rate estimates how many emission excursions are noise/artefacts.
 4. Tests D1-D3 (trial_log #20) against vari_flaring_star (independent G-band flare pipeline).
Outputs: results/ucd_source_stats.parquet, results/ucd_excursions.csv, printed test results.
"""
import re

import numpy as np
import pandas as pd
from scipy.stats import binomtest, spearmanr
from sklearn.metrics import roc_auc_score

from tap import CACHE, DATA, RESULTS, query

Z = 5.0


def robust_sd(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def fit_s0(ep):
    lo, hi = 0.0, 50.0
    for _ in range(50):
        s0 = (lo + hi) / 2
        sd = robust_sd((ep.ew - ep.med) / np.sqrt(ep.unc ** 2 + s0 ** 2))
        lo, hi = (s0, hi) if sd > 1 else (lo, s0)
    return (lo + hi) / 2


def flares(ids):
    parts = []
    ids = list(ids)
    for i in range(0, len(ids), 400):
        chunk = ",".join(str(int(s)) for s in ids[i:i + 400])
        try:
            parts.append(query(f"SELECT source_id, num_flares, flares_time, flares_g_amplitude FROM gaiadr4.vari_flaring_star "
                               f"WHERE source_id IN ({chunk})", name=f"ucd_flare_{i // 400:03d}"))
        except Exception as e:
            print("flare chunk", i, "failed/empty:", str(e)[:80])
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["source_id"])


def parse_times(s):
    return [float(x) for x in re.findall(r"[-+]?\d+\.\d+(?:[eE][-+]?\d+)?", str(s))]


def main():
    # Archive EWs are all zero (DR4 known issue "APValuesHalpha", verified: 280,920/280,920 non-null EWs == 0).
    # Use the DPAC fix file (data/ucd_halpha_fixed.parquet, from gaia-dr4-known-issue-APValuesHalpha.zip).
    ep = pd.read_parquet(DATA / "ucd_halpha_fixed.parquet")
    # observation_time is OBMT in ns (known issue); DPAC conversion, precise to a few minutes:
    # TCB days since J2010 = JD2015 - JD2010 + (OBMT/2.16e13 - 1717.6256 rev) / (4 rev/day)
    ep["t_gaia"] = 2457023.75 - 2455197.5 + (ep.observation_time / 2.16e13 - 1717.6256) / 4.0
    src = pd.read_parquet(CACHE / "ucd_src.parquet")  # written by fetch_ucd.py
    n0 = len(ep)
    ep = ep.rename(columns={"ew_espucd_halpha": "ew", "ew_espucd_halpha_uncertainty": "unc"})
    ep = ep[ep.ew.notna() & ep.unc.notna() & (ep.unc > 0) & (ep.flags_espucd <= 3)].copy()
    print(f"epochs {n0} -> {len(ep)} clean; sources {ep.source_id.nunique()}")
    ep = ep[ep.groupby("source_id").ew.transform("size") >= 8]
    ep["med"] = ep.groupby("source_id").ew.transform("median")
    z_raw = (ep.ew - ep.med) / ep.unc
    print(f"robust SD of raw z (quoted errors only): {robust_sd(z_raw):.3f}")
    s0 = fit_s0(ep)
    ep["z"] = (ep.ew - ep.med) / np.sqrt(ep.unc ** 2 + s0 ** 2)
    print(f"s0 = {s0:.3f} A; pooled robust SD(z) = {robust_sd(ep.z):.3f}")
    ep = ep.merge(src[["source_id", "phot_rp_mean_mag"]], on="source_id", how="left")
    ep["rp_bin"] = pd.cut(ep.phot_rp_mean_mag, [0, 14, 15, 15.5, 16, 16.5, 17, 18, 25])
    cal = ep.groupby("rp_bin", observed=True).agg(n=("z", "size"), sd=("z", robust_sd),
                                                   f_em=("z", lambda z: (z <= -Z).mean()),
                                                   f_abs=("z", lambda z: (z >= Z).mean()))
    print("calibration by RP bin (sd should be ~1; f_abs is the artefact null):\n", cal.to_string())
    n_em, n_abs = int((ep.z <= -Z).sum()), int((ep.z >= Z).sum())
    print(f"emission excursions z<=-{Z}: {n_em}; absorption excursions z>=+{Z}: {n_abs}; "
          f"Gaussian expectation per side: {len(ep) * 2.87e-7:.2f}")

    ep["is_em"], ep["is_abs"] = ep.z <= -Z, ep.z >= Z
    g = ep.groupby("source_id")
    s = pd.DataFrame({"n": g.z.size(), "med_ew": g.med.first(), "sd_ew": g.ew.apply(robust_sd),
                      "med_unc": g.unc.median(), "n_em": g.is_em.sum(), "n_abs": g.is_abs.sum(),
                      "zmin": g.z.min(), "rp": g.phot_rp_mean_mag.first()}).reset_index()
    s["f_em"] = s.n_em / s.n
    print("per-source stats done", flush=True)
    fl = flares(sorted(pd.read_parquet(CACHE / "ucd_src.parquet").source_id.astype("int64")))  # same chunks as fetch
    s["flaring"] = s.source_id.isin(fl.source_id)
    print(f"sources {len(s)}; in vari_flaring_star {int(s.flaring.sum())}")

    # D1
    if s.flaring.sum() >= 5:
        auc = roc_auc_score(s.flaring, s.f_em + 1e-6 * (-s.zmin))  # tie-break by most extreme epoch
        print(f"D1 AUC(f_em; flaring vs not) = {auc:.3f}  -> {'PASS' if auc >= 0.60 else 'FAIL'} (>= 0.60)")
    # D2: excursions near catalogued G-band flare times vs random epochs of the same sources
    if len(fl):
        ft = {int(r.source_id): parse_times(r.flares_time) for r in fl.itertuples()}
        e = ep[ep.source_id.isin(ft)].copy()
        e["near_flare"] = [any(abs(t - x) < 0.1 for x in ft[int(sid)]) for sid, t in zip(e.source_id, e.t_gaia)]
        exc = e[e.z <= -Z]
        p_rand = e.near_flare.mean()
        k, n = int(exc.near_flare.sum()), len(exc)
        if n:
            p = binomtest(k, n, p_rand, alternative="greater").pvalue
            print(f"D2: {k}/{n} excursion epochs within 0.1 d of a G flare vs base rate {p_rand:.4f}; p = {p:.2e} -> "
                  f"{'PASS' if p < 0.01 else 'FAIL'}")
        print("time ranges: epochs", e.t_gaia.min(), e.t_gaia.max(),
              "flares", min(min(v) for v in ft.values() if v), max(max(v) for v in ft.values() if v))
    # D3
    rho = spearmanr(s.f_em, s.rp, nan_policy="omit").statistic
    print(f"D3 Spearman(f_em, RP) = {rho:.3f} -> {'PASS' if abs(rho) < 0.3 else 'FAIL'}")

    s = s.merge(src, on="source_id", how="left", suffixes=("", "_src"))
    s.to_parquet(RESULTS / "ucd_source_stats.parquet", index=False)
    exc = ep[ep.z <= -Z].merge(s[["source_id", "n", "n_em", "n_abs", "flaring", "teff_espucd", "parallax",
                                   "youthindex_espucd", "phot_g_mean_mag"]], on="source_id")
    exc.sort_values("z").to_csv(RESULTS / "ucd_excursions.csv", index=False)
    print("top sources by number of emission excursions:")
    print(s.sort_values(["n_em", "zmin"], ascending=[False, True]).head(25)[
        ["source_id", "n", "n_em", "n_abs", "zmin", "med_ew", "sd_ew", "rp", "teff_espucd", "parallax",
         "youthindex_espucd", "flaring"]].to_string())
    print("DONE")


if __name__ == "__main__":
    main()
