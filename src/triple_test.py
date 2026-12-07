"""Trial #57: can the 17 RV-confirmed dark companions (#55/#56) be hierarchical triples, an inner pair of
main-sequence stars posing as one heavy dark companion?

Idea copied from Shahaf+2019/2023 (AMRF triage), who rule out triples by asking whether an inner twin pair of
main-sequence stars (the faintest way to put mass Mc in a companion, since L ~ M^4) could produce the observed
photocentre orbit. We add the second observable #55 gave us: the primary's RV amplitude.

Model, for companion mass Mc that is either one MS star (SINGLE) or two equal MS stars (TWIN):
  light fraction  beta = L_c / L_sys in G, from the Pecaut & Mamajek (EEM 2022.04) M_G-mass table and the
                  observed dereddened system M_G (E(B-V) = full SFD/S&F column from IRSA: the largest extinction,
                  so the brightest primary and the smallest beta, i.e. the hardest case for excluding a triple)
  photocentre     alpha = parallax * a_rel * |f - beta|, f = Mc/(M1+Mc), a_rel = ((M1+Mc) P_yr^2)^(1/3) AU
  RV ratio        R = K_obs/K_pred(dark) = f / |f - beta|   (R = 1 for a dark companion)
Mc is solved from alpha (M1 = DPAC NssMasses m1); every root gives a predicted R, and the smallest is used.
K_obs and its error: Keplerian fit to the DR4 epoch RVs with P, e fixed (cc_rvtest.fit_fixed), error from 100
bootstrap resamples of the epochs. Epochs from the Gaia DataLink (first science use of the fixed route),
checked against the bulk-CDN copies from #55.

Pre-registered (docs/trial_log.md #57):
  TWIN_EXCLUDED_ASTROMETRY if no twin-pair mass reproduces alpha with beta < 1;
  TWIN_EXCLUDED_RV if R_obs + 2 sigma_R < R_pred(twin); else TWIN_ALLOWED. Same rules for SINGLE.
  Validation (does R respond to light as modelled?): ordinary luminous astrometric binaries (DPAC m2/m1
  0.6-0.95, Orbital, significance >= 20, parallax/error >= 20, 20 < P < 1500 d, G_RVS <= 12, >= 8 RV transits;
  up to 40, random): SINGLE-model R_pred vs R_obs. PASS if median(R_obs/R_pred) is in [0.8, 1.25] and >= 60%
  agree within 2 sigma.
Output: results/triple_test.csv. Usage: python src/triple_test.py
"""
import numpy as np
import pandas as pd
import requests

import datalink
import gaia_bulk
from cc_rvtest import fit_fixed
from rv_epochs import COLS, OUT, clean, epochs
from sdb_redden import ebv
from tap import CACHE, DATA, RESULTS, query, save_csv

EEM = "https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt"
RNG = np.random.default_rng(57)


def ms_table():
    f = CACHE / "eem_dwarf_2022.txt"
    if not f.exists():
        f.write_text(requests.get(EEM, timeout=120).text, encoding="utf-8")
    hdr, rows = None, []
    for line in f.read_text(encoding="utf-8").splitlines():
        if line.startswith("#SpT"):
            if hdr:
                break
            hdr = line[1:].split()
            continue
        if hdr and line.strip() and not line.startswith("#"):
            tok = line.split()
            if len(tok) == len(hdr):
                rows.append(dict(zip(hdr, tok)))
    d = pd.DataFrame(rows)[["SpT", "M_G", "Msun"]]
    for c in ["M_G", "Msun"]:
        d[c] = pd.to_numeric(d[c].str.rstrip(":*"), errors="coerce")
    d = d.dropna().sort_values("Msun")
    return d[(d.Msun >= 0.08) & (d.Msun <= 2.8)].reset_index(drop=True)


T = ms_table()


def mg_ms(m):
    return np.interp(np.log10(m), np.log10(T.Msun), T.M_G)


def r_pred(alpha, plx, P_d, M1, MG0, twin):
    """Smallest predicted K_obs/K_pred over all companion masses that reproduce alpha (nan: none does)."""
    Mc = np.geomspace(0.16 if twin else 0.08, 4.0, 2000)
    mgc = mg_ms(Mc / 2) - 2.5 * np.log10(2) if twin else mg_ms(Mc)
    beta = 10 ** (-0.4 * (mgc - MG0))
    f = Mc / (M1 + Mc)
    a0 = plx * ((M1 + Mc) * (P_d / 365.25) ** 2) ** (1 / 3) * np.abs(f - beta)
    g = a0 - alpha
    ok = beta < 1
    idx = np.where(ok[:-1] & ok[1:] & (np.sign(g[:-1]) != np.sign(g[1:])))[0]
    if not len(idx):
        return np.nan, np.nan, np.nan
    R = f[idx] / np.abs(f[idx] - beta[idx])
    k = int(np.argmin(R))
    return float(R[k]), float(Mc[idx[k]]), float(beta[idx[k]])


def k_fit(t, v, e, P, ecc, nboot=100):
    chi, par = fit_fixed(t, v, e, P, ecc)
    if par is None:
        return np.nan, np.nan
    ks = []
    for _ in range(nboot):
        i = RNG.integers(0, len(v), len(v))
        if len(np.unique(i)) < 5:
            continue
        _, pb = fit_fixed(t[i], v[i], e[i], P, ecc)
        ks.append(pb[1] if pb else 0.0)
    return float(par[1]), float(np.std(ks))


def rv_epochs_dl(d):
    tcol = next(c for c in ["obs_time_rv", "rv_obs_time", "obs_time"] if c in d.columns)
    d = d.rename(columns={tcol: "obs_time_rv"})
    d = clean(d)
    t, v, e = (d[c].to_numpy(float) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
    return epochs(t, v, e) if len(v) >= 2 else (t, v, e)


def baseline():
    a = pd.read_parquet(DATA / "dr4_nss_astro.parquet")
    a = a[(a.solution_type == "Orbital") & (a.significance >= 20) & (a.parallax / a.parallax_error >= 20)
          & (a.period > 20) & (a.period < 1500)]
    m = pd.read_parquet(DATA / "dr4_nss_masses.parquet", columns=["source_id", "m1", "m2"])
    a = a.merge(m, on="source_id")
    a = a[(a.m2 / a.m1 >= 0.6) & (a.m2 / a.m1 <= 0.95)]
    print(f"baseline pool {len(a)}", flush=True)
    s = a.sample(min(len(a), 1999), random_state=57)
    ids = ",".join(map(str, s.source_id))
    rv = query(f"SELECT source_id, rv_nb_stat_transits_robust AS n_rv, external_apparent_grvs AS grvs "
               f"FROM gaiadr4.all_source_rvs WHERE source_id IN ({ids})", name="t57_base_rvs", timeout=300)
    s = s.merge(rv, on="source_id")
    s = s[(s.grvs <= 12) & (s.n_rv >= 8)]
    s = s.sample(min(len(s), 40), random_state=57)
    ids = ",".join(map(str, s.source_id))
    gs = query(f"SELECT source_id, phot_g_mean_mag AS gmag, bp_rp FROM gaiadr4.gaia_source WHERE source_id IN ({ids})",
               name="t57_base_gs", timeout=300)
    inc = query(f"SELECT source_id, inclination FROM gaiadr4.nss_two_body_orbit WHERE solution_type = 'Orbital' "
                f"AND source_id IN ({ids})", name="t57_base_inc", timeout=300)
    s = s.merge(gs, on="source_id").merge(inc, on="source_id")
    s["abs_g"] = s.gmag + 5 * np.log10(s.parallax / 100)
    s = s.rename(columns={"m1": "m1_used"})
    s["set"] = "baseline"
    print(f"baseline sample {len(s)}", flush=True)
    return s


def main():
    print(f"EEM table: {len(T)} rows, M_G {T.M_G.min()}..{T.M_G.max()}", flush=True)
    c = pd.read_csv(RESULTS / "cc_dark_vet.csv", dtype={"source_id": "int64"})
    c = c[c.set == "candidate"].drop(columns=["parallax"])
    a = pd.read_parquet(DATA / "dr4_nss_astro.parquet")
    a = a[a.solution_type == "Orbital"][["source_id", "ra", "dec", "parallax", "parallax_error", "semi_major_axis_error"]]
    c = c.merge(a, on="source_id")
    b = baseline()
    cols = ["source_id", "set", "ra", "dec", "period", "eccentricity", "inclination", "semi_major_axis",
            "semi_major_axis_error", "parallax", "parallax_error", "m1_used", "abs_g", "bp_rp", "grvs"]
    t = pd.concat([c[cols], b[cols]], ignore_index=True)

    dl = datalink.fetch(t.source_id.tolist(), "EPOCH_PARAMETERS_RVS_SINGLE")
    print("DataLink RVS columns:", list(next(v for v in dl.values() if len(v)).columns), flush=True)
    # route check: DataLink vs bulk-CDN epochs (#55 cache) for the candidates
    bulk = gaia_bulk.fetch(c.source_id.tolist(), cols=COLS, outdir=OUT, product="rv_single")
    for s in c.source_id:
        if s in bulk and s in dl:
            x = np.sort(bulk[s].radial_velocity.dropna().to_numpy())
            y = np.sort(dl[s].radial_velocity.dropna().to_numpy())
            dv = float(np.max(np.abs(x - y))) if len(x) == len(y) and len(x) else np.nan
            print(f"  route check {s}: RVs bulk {len(x)}, DataLink {len(y)}; max |dRV| {dv}", flush=True)

    rows = []
    for r in t.itertuples():
        out = {"source_id": r.source_id}
        tt, vv, ee = rv_epochs_dl(dl[r.source_id]) if r.source_id in dl and len(dl[r.source_id]) else ([], [], [])
        if len(vv) < 8:
            rows.append({**out, "n_epochs": len(vv)})
            continue
        K, sK = k_fit(tt, vv, ee, r.period, r.eccentricity)
        Kp = (2 * np.pi * (r.semi_major_axis / r.parallax) * np.sin(np.radians(r.inclination))
              / (r.period / 365.25 * np.sqrt(1 - r.eccentricity ** 2)) * 4.74047)
        sKp = Kp * np.hypot(r.semi_major_axis_error / r.semi_major_axis, r.parallax_error / r.parallax)
        R = K / Kp
        sR = R * np.hypot(sK / K, sKp / Kp) if K > 0 else np.nan
        e_bv = ebv(r.ra, r.dec)
        MG0 = r.abs_g - 2.6 * (e_bv if e_bv is not None else 0.0)
        o = {**out, "n_epochs": len(vv), "K_obs": K, "sK": sK, "K_pred": Kp, "R_obs": R, "sR": sR, "ebv": e_bv, "MG0": MG0}
        for name, twin in [("single", False), ("twin", True)]:
            Rp, Mc, beta = r_pred(r.semi_major_axis, r.parallax, r.period, r.m1_used, MG0, twin)
            if np.isnan(Rp):
                v = "EXCLUDED_ASTROMETRY"
            elif R + 2 * sR < Rp:
                v = "EXCLUDED_RV"
            else:
                v = "ALLOWED"
            o.update({f"R_{name}": Rp, f"Mc_{name}": Mc, f"beta_{name}": beta, f"v_{name}": v})
        rows.append(o)
        print(f"  {r.set} {r.source_id}: R_obs {R:.2f}+-{sR:.2f}, single {o['R_single']:.2f} {o['v_single']}, "
              f"twin {o['R_twin']:.2f} {o['v_twin']}", flush=True)
    res = t.merge(pd.DataFrame(rows), on="source_id", how="left")
    save_csv(res, RESULTS / "triple_test.csv")

    bb = res[(res.set == "baseline") & res.R_single.notna() & res.R_obs.notna()]
    ratio = bb.R_obs / bb.R_single
    within = (np.abs(bb.R_obs - bb.R_single) < 2 * bb.sR).mean()
    ok = 0.8 <= ratio.median() <= 1.25 and within >= 0.6
    print(f"VALIDATION ({len(bb)} luminous binaries): median R_obs/R_single {ratio.median():.2f}, "
          f"{within:.0%} within 2 sigma -> {'PASS' if ok else 'FAIL'}")
    bl = res[(res.set == "baseline") & res.R_obs.notna()]
    print(f"baseline R_obs: median {bl.R_obs.median():.2f}; {(bl.R_obs >= 1.3).mean():.0%} >= 1.3 (would be LUMINOUS_HINT in #55); "
          f"single-model beta median {bl.beta_single.median():.2f}")
    cc = res[res.set == "candidate"]
    print(pd.crosstab(cc.v_twin.fillna("NO_FIT"), cc.v_single.fillna("NO_FIT")).to_string())
    pd.set_option("display.width", 250)
    print(cc[["source_id", "period", "eccentricity", "m1_used", "abs_g", "MG0", "n_epochs", "R_obs", "sR", "R_single",
              "beta_single", "v_single", "R_twin", "Mc_twin", "beta_twin", "v_twin"]].round(3).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
