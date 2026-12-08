"""Trial #78: Shahaf+2019/2023 astrometric mass-ratio function (AMRF) triage of every DR4 astrometric orbit,
pre-registered in this docstring before the selection ran. Copies the published method that produced the 1,296
DR3 class-III (compact companion) candidates, instead of our own M2 > M1 rule (#64), whose output failed the
published population's eccentricity signature (#77b).

AMRF  A = (alpha / parallax) * M1^(-1/3) * P_yr^(-2/3).  With a_rel = (M1+M2)^(1/3) P^(2/3) and photocentre
alpha/parallax = a_rel |f - beta| (f = M2/(M1+M2), beta = companion light fraction in G):
  A = (1+q)^(1/3) |q/(1+q) - beta(q)|.
Class III: A above the largest value any luminous companion can give: a single main-sequence star of mass <= M1,
or an inner twin pair of main-sequence stars of total mass <= 2 M1 (the faintest way to hide mass, L ~ M^4).
Mass-luminosity in G: Pecaut & Mamajek EEM table (triple_test.mg_ms), as Shahaf used a main-sequence M-L relation.
M1 = DPAC m1 (NssMasses). Robust class III: A - 2 sigma_A > A_twin_max(m1_upper)  (upper M1 = harder, #74).
Quality: Orbital solutions, significance >= 20, parallax/error >= 10, P < 1500 d (#54b: longer periods give
spurious massive companions), DPAC m1 0.4-1.4; main-sequence host from DR4 photometry M_G > 4 (BP-RP) - 1.5,
M_G > 2.5 (fetched only for rows that pass the A cut).
Pre-registered validations (the list is used only if all pass):
  V1 recall: of the Shahaf+2023 class-III stars with a DR4 Orbital solution passing the same quality cuts, >= 50%
     must be class III here (DR3 and DR4 orbits differ, so 100% is not expected).
  V2 population: the eccentricity distribution of our class III at P 50-1500 d must be WD-like by the #77 rule
     (median e <= baseline - 0.1, KS p < 0.01), as the Shahaf control was (#77b: 0.110 vs 0.282).
  V3 specificity: ordinary binaries with DPAC flux ratio >= 0.2 (DPAC detected companion light): <= 5% class III.
Output: results/amrf_dr4.csv (all class III), results/amrf_dr4_new.csv after novelty (#78b).
Usage: python src/amrf_dr4.py"""
import io
import numpy as np
import pandas as pd
import requests
from scipy.stats import ks_2samp
from tap import DATA, RESULTS, query, save_csv
from triple_test import mg_ms


def lum(m):
    return 10 ** (-0.4 * mg_ms(np.asarray(m, float)))


def amrf_limits(M1):
    """Largest AMRF from a luminous single MS companion (q <= 1) and from an inner twin pair (Mc <= 2 M1)."""
    q = np.linspace(0.02, 1.0, 400)
    L1 = lum(M1)
    b1 = lum(q * M1) / (L1 + lum(q * M1))
    a_single = np.max((1 + q) ** (1 / 3) * np.abs(q / (1 + q) - b1))
    qc = np.linspace(0.04, 2.0, 600)
    l2 = 2 * lum(qc * M1 / 2)
    b2 = l2 / (L1 + l2)
    a_twin = np.max((1 + qc) ** (1 / 3) * np.abs(qc / (1 + qc) - b2))
    return a_single, a_twin


def main(sol="Orbital", m1lo=0.4, m1hi=1.4, tag="", sigmin=20.0, plxmin=10.0, mgmin=2.5):
    """#78: defaults. #78d (pre-registered in the trial log): sol AstroSpectroSB1 and/or M dwarf hosts m1 0.15-0.4,
    same rules and the same V1-V3 checks (V1 only where Shahaf stars exist). #97: A/early-F hosts, m1 1.4-2.4 with
    the main-sequence floor M_G > mgmin = 0.5 instead of 2.5."""
    grid = np.linspace(0.12, max(1.6, m1hi + 0.2), 149)
    lim = np.array([amrf_limits(m) for m in grid])
    a_s, a_t = (lambda m: np.interp(m, grid, lim[:, 0])), (lambda m: np.interp(m, grid, lim[:, 1]))
    print(f"limits: M1 0.5 single {a_s(0.5):.3f} twin {a_t(0.5):.3f}; M1 1.0 single {a_s(1.0):.3f} twin {a_t(1.0):.3f}"
          f" (Shahaf+2019 Fig: twin limit ~0.4-0.5 for solar-type)", flush=True)
    a = pd.read_parquet(DATA / "dr4_nss_astro.parquet").drop_duplicates("source_id")
    m = pd.read_parquet(DATA / "dr4_nss_masses.parquet").drop_duplicates("source_id")[["source_id", "m1", "m1_upper", "fluxratio"]]
    q = a[(a.solution_type == sol) & (a.significance >= sigmin) & (a.parallax / a.parallax_error >= plxmin) & (a.period < 1500)]
    q = q.merge(m, on="source_id")
    q = q[q.m1.between(m1lo, m1hi)].copy()
    Pyr = q.period / 365.25
    q["A"] = q.semi_major_axis / q.parallax * q.m1 ** (-1 / 3) * Pyr ** (-2 / 3)
    q["sA"] = q.A * np.sqrt((q.semi_major_axis_error / q.semi_major_axis) ** 2 + (q.parallax_error / q.parallax) ** 2
                            + (2 / 3 * q.period_error.fillna(0) / q.period) ** 2)
    mu = q.m1_upper.fillna(q.m1)
    q["A_up"] = q.A * (q.m1 / mu) ** (1 / 3)  # A evaluated with M1 = m1_upper
    q["cls"] = np.where(q.A > a_t(q.m1), "III", np.where(q.A > a_s(q.m1), "II", "I"))
    q["robust_III"] = (q.A_up - 2 * q.sA * (q.m1 / mu) ** (1 / 3)) > a_t(mu)
    print(f"quality orbits {len(q)}: class {q.cls.value_counts().to_dict()}; robust III {int(q.robust_III.sum())}", flush=True)

    # V3 specificity (before photometry: flux ratio is DPAC's)
    lumc = q[q.fluxratio >= 0.2]
    print(f"V3 (DPAC flux ratio >= 0.2, n={len(lumc)}): class III {(lumc.cls == 'III').mean():.3f}, robust {lumc.robust_III.mean():.3f} (<= 0.05)")

    # photometry for class III rows (and the Shahaf control) to apply the main-sequence cut
    sh = shahaf_ids()
    need = q[(q.cls == "III") | q.source_id.isin(sh)]
    ids = need.source_id.tolist()
    print(f"photometry for {len(ids)} rows", flush=True)
    ph = pd.concat([query("SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp FROM gaiadr4.gaia_source WHERE source_id IN ("
                          + ",".join(map(str, ids[i:i + 1999])) + ")", name=f"amrf78_{i}_{len(ids)}")
                    for i in range(0, len(ids), 1999)], ignore_index=True)
    need = need.drop(columns=[c for c in ("ra", "dec") if c in need]).merge(ph, on="source_id", how="left")  # one position set (#78b crash)
    need["abs_g"] = need.phot_g_mean_mag + 5 * np.log10(need.parallax / 100)
    need["ms"] = (need.abs_g > 4 * need.bp_rp - 1.5) & (need.abs_g > mgmin)

    # V1 recall on Shahaf class III
    c = need[need.source_id.isin(sh)]
    print(f"V1: Shahaf class III with a quality DR4 Orbital solution: {len(c)}; class III here {(c.cls == 'III').mean():.2f}, "
          f"robust {c.robust_III.mean():.2f}; class counts {c.cls.value_counts().to_dict()} (>= 0.50)")
    iii = need[(need.cls == "III") & need.ms].copy()
    iii["in_shahaf"] = iii.source_id.isin(sh)

    # V2 eccentricity, P 50-1500, against ordinary binaries (as #77)
    b = q[(q.cls == "I") & q.period.between(50, 1500)]
    for lab, s in (("class III (MS)", iii), ("robust III (MS)", iii[iii.robust_III]), ("new (not Shahaf) robust III", iii[iii.robust_III & ~iii.in_shahaf])):
        e = s[s.period.between(50, 1500)].eccentricity.dropna()
        p = ks_2samp(e, b.eccentricity.dropna()).pvalue if len(e) > 4 else np.nan
        v = "WD-LIKE" if (len(e) > 4 and e.median() <= b.eccentricity.median() - 0.1 and p < 0.01) else "NOT WD-LIKE"
        print(f"V2 {lab}: n {len(e)}, median e {e.median():.3f}, frac e<0.1 {(e < 0.1).mean():.2f}; class-I baseline median "
              f"{b.eccentricity.median():.3f}; KS p {p:.2g} -> {v}")
    print(f"class III MS: {len(iii)}; robust {int(iii.robust_III.sum())}; in Shahaf+2023 {int(iii.in_shahaf.sum())}; "
          f"robust and not in Shahaf {int((iii.robust_III & ~iii.in_shahaf).sum())}")
    save_csv(iii, RESULTS / f"amrf_dr4{tag}.csv")
    print("DONE")


def shahaf_ids():
    for mirror in ("https://vizier.idia.ac.za", "https://vizier.cfa.harvard.edu"):
        r = requests.get(f"{mirror}/viz-bin/asu-tsv", timeout=300, params={"-source": "J/MNRAS/518/2991/table1",
                         "-out": "GaiaDR3,PIII", "PIII": ">0.5", "-out.max": "unlimited"})
        if r.ok and "Error=" not in r.text:
            lines = [l for l in r.text.splitlines() if l and not l.startswith("#")]
            d = pd.read_csv(io.StringIO("\n".join([lines[0]] + [x for x in lines[3:] if not x.startswith("---")])), sep="\t")
            d = d[pd.to_numeric(d.PIII, errors="coerce") > 0.5]
            return set(d.GaiaDR3.astype("int64"))
    raise RuntimeError("Shahaf table not reachable: V1 cannot run (never 'no match')")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:  # e.g. python src/amrf_dr4.py Orbital 0.15 0.4 _mdw
        main(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4],
             *(float(x) for x in sys.argv[5:8]))  # optional: sigmin plxmin (#78f loose tier) mgmin (#97)
    else:
        main()
