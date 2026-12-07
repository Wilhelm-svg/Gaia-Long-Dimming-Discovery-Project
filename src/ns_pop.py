"""Trial #54c: are the 611 NS-mass dark-companion candidates (#54b) a distinct population or the noisy tail of
massive white dwarfs and triples?

Two simple, pre-registered tests (docs/trial_log.md #54c):
 1. Measurement robustness. f_ast ~ (a/parallax)^3, so sigma_f/f = 3 sqrt((s_a/a)^2 + (s_plx/plx)^2). Recompute
    M2 with f lowered by 2 sigma (M2_low2). ROBUST_NS if M2_low2 >= 1.3 Msun.
 2. Population shape. For all quality orbits (significance >= 20, parallax/error >= 20, P < 1500 d) around
    solar-type primaries (DPAC m1 0.7-1.0 Msun, so no photometry is needed and M1 is narrow), histogram M2_dark
    in 0.05-Msun bins over 0.3-3 Msun. El-Badry+2024 (DR3) found NS candidates clustered at 1.2-2 Msun, separated
    from the WD + luminous-companion population. A distinct NS population shows a dip near 1.1-1.3 and a bump
    above; a smooth monotonic decline means the tail is not separable with Gaia data alone.
Output: results/ns_pop.csv (histogram), results/ns_robust.csv. Usage: python src/ns_pop.py
"""
import numpy as np
import pandas as pd

from astro_triage import m2_dark
from tap import DATA, RESULTS, save_csv


def main():
    a = pd.read_parquet(DATA / "dr4_nss_astro.parquet")
    m = pd.read_parquet(DATA / "dr4_nss_masses.parquet").drop_duplicates("source_id")[["source_id", "m1"]]
    a = a.merge(m, on="source_id", how="left")
    q = a[(a.significance >= 20) & (a.parallax / a.parallax_error >= 20) & (a.period < 1500) & a.m1.between(0.7, 1.0)].copy()
    q["f_ast"] = (q.semi_major_axis / q.parallax) ** 3 / (q.period / 365.25) ** 2
    q["M2"] = m2_dark(q.f_ast, q.m1)
    edges = np.round(np.arange(0.3, 3.0001, 0.05), 2)
    h, _ = np.histogram(q.M2, edges)
    hist = pd.DataFrame({"lo": edges[:-1], "n": h})
    save_csv(hist, RESULTS / "ns_pop.csv")
    print(f"{len(q):,} quality orbits with DPAC m1 0.7-1.0, P < 1500 d")
    for r in hist.itertuples():
        if r.lo >= 0.6:
            print(f"  {r.lo:4.2f}  {r.n:6d}  {'#' * int(np.ceil(np.log10(r.n + 1) * 15))}")
    # local slope test: ratio of counts in neighbouring 0.2-Msun windows
    def n(lo, hi):
        return int(((q.M2 >= lo) & (q.M2 < hi)).sum())
    w = [(0.9, 1.1), (1.1, 1.3), (1.3, 1.5), (1.5, 1.7), (1.7, 1.9)]
    print("windows:", {f"{lo}-{hi}": n(lo, hi) for lo, hi in w})
    # POST HOC (not pre-registered; the histogram showed no dip but a flattening at 1.40-1.55): fit a straight
    # line to log10(counts) on side bands 1.00-1.35 and 1.65-2.30, predict 1.40-1.60, Poisson excess.
    # The look-elsewhere effect applies (the window was chosen after seeing the data), so this is exploratory.
    for sub, (m1lo, m1hi) in {"m1 0.7-1.0": (0.7, 1.0), "m1 1.0-1.3 (independent)": (1.0, 1.3)}.items():
        s = a[(a.significance >= 20) & (a.parallax / a.parallax_error >= 20) & (a.period < 1500) & a.m1.between(m1lo, m1hi)]
        M2 = m2_dark((s.semi_major_axis / s.parallax) ** 3 / (s.period / 365.25) ** 2, s.m1)
        hh, _ = np.histogram(M2, edges)
        x = edges[:-1] + 0.025
        side = ((x >= 1.0) & (x < 1.35)) | ((x >= 1.65) & (x < 2.3))
        win = (x >= 1.4) & (x < 1.6)
        ok = side & (hh > 0)
        p = np.polyfit(x[ok], np.log10(hh[ok]), 1)
        pred = (10 ** np.polyval(p, x[win])).sum()
        obs = hh[win].sum()
        print(f"{sub}: 1.40-1.60 observed {obs}, smooth prediction {pred:.0f}, excess {(obs - pred) / np.sqrt(pred):+.1f} sigma")

    c = pd.read_csv(RESULTS / "ns_candidates_new.csv", dtype={"source_id": "int64"})
    t = pd.read_csv(RESULTS / "astro_vet.csv", dtype={"source_id": "int64"})
    t = t[(t.cls == "NS_CANDIDATE") & (t.in_papers.fillna("").astype(str) == "")]
    if "semi_major_axis_error" not in t:
        t = t.merge(a[["source_id", "semi_major_axis_error"]], on="source_id", how="left")
    rel = np.sqrt((t.semi_major_axis_error / t.semi_major_axis) ** 2 + (t.parallax_error / t.parallax) ** 2)
    t["f_low2"] = t.f_ast * np.clip(1 - 2 * 3 * rel, 0.01, None)
    t["M2_low2"] = m2_dark(t.f_low2, t.m1_used)
    t["robust_ns"] = t.M2_low2 >= 1.3
    save_csv(t[t.robust_ns].sort_values("M2_low2", ascending=False), RESULTS / "ns_robust.csv")
    print(f"NS candidates not in papers: {len(t)}; ROBUST_NS (M2 - 2 sigma >= 1.3): {int(t.robust_ns.sum())}; "
          f"of the 144 with M2 >= 1.5: {int(t[t.source_id.isin(c.source_id)].robust_ns.sum())}")
    pd.set_option("display.width", 250)
    cols = ["source_id", "period", "eccentricity", "significance", "parallax", "gmag", "abs_g", "bp_rp", "m1_used", "M2_dark",
            "M2_low2", "m2_dpac", "simbad_id"]
    print(t[t.robust_ns].sort_values("M2_low2", ascending=False)[cols].head(30).round(2).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
