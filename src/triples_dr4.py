"""Trial #79: hierarchical-triple candidates from DR4 sources carrying two NSS solutions with very different
periods, pre-registered in this docstring before the selection ran. New in DR4: a source can have more than one
NSS solution (scratch/_multi_size.py: 223,438 sources; 6,132 EclipsingBinary+Orbital, 1,144 EclipsingBinary+SB1,
100,931 Orbital+SB1). DR3 allowed one solution per source, so these combinations have not been mined before.

Physics: a short inner period (eclipses, or an SB1 orbit) and a much longer outer period (astrometric or SB1
orbit) on the same star is a hierarchical triple: the photocentre of a P ~ days pair cannot move by a detectable
amount, so a long astrometric orbit around an eclipsing star is a third body. Simple rules only:
  Inner: EclipsingBinary period (pop EB) or SB1 period (pop SB1). Outer: Orbital or AstroSpectroSB1 period.
  Quality: outer significance >= 20, parallax/error >= 10; SB1 inner significance >= 20.
  Ratio P_out / P_in >= 5 and dynamically stable by Mardling & Aarseth (2001) with q_out = 0.5:
     a_out/a_in > 2.8 (1.5)^(2/5) (1+e_out)^(2/5) (1-e_out)^(-6/5), P ratio = (a ratio)^(3/2) * sqrt(2/3).
Pre-registered checks:
  C1 artefact pile-up: the inner-period and outer-period distributions must not concentrate (> 3x the smooth
     neighbouring density) at Gaia scanning-law periods (62.97 d precession, 365.25 d and halves); peaks are listed.
  C2 recall: Tokovinin Multiple Star Catalogue (VizieR J/ApJS/235/6, positions cross-matched locally within 3")
     stars in the parent sample with a known triple/quadruple: report the fraction classified as triple here.
     (Informative only; MSC is dominated by bright resolved systems.)
  C3 novelty: SIMBAD 2" J2000, MSC, Gaia ids in the cached arXiv texts.
Output: results/triples_dr4.csv. Usage: python src/triples_dr4.py"""
import numpy as np
import pandas as pd
from tap import DATA, RESULTS, save_csv


def ma_stable(ratio, e_out):
    a_crit = 2.8 * 1.5 ** 0.4 * (1 + e_out) ** 0.4 * (1 - e_out) ** -1.2
    return ratio > a_crit ** 1.5 * np.sqrt(2 / 3)


def main():
    o = pd.read_parquet(DATA / "dr4_nss_orbits.parquet")
    a = pd.read_parquet(DATA / "dr4_nss_astro.parquet", columns=["source_id", "solution_type", "parallax", "parallax_error"]).drop_duplicates(["source_id", "solution_type"])
    outer = o[o.solution_type.isin(["Orbital", "AstroSpectroSB1"]) & (o.significance >= 20)]
    outer = outer.merge(a, on=["source_id", "solution_type"], how="left")
    outer = outer[outer.parallax / outer.parallax_error >= 10][["source_id", "solution_type", "period", "eccentricity", "significance", "parallax"]]
    outer.columns = ["source_id", "outer_type", "p_out", "e_out", "sig_out", "parallax"]
    eb = o[o.solution_type == "EclipsingBinary"][["source_id", "period"]].rename(columns={"period": "p_in"}).assign(inner_type="EB")
    sb = o[(o.solution_type == "SB1") & (o.significance >= 20)][["source_id", "period"]].rename(columns={"period": "p_in"}).assign(inner_type="SB1")
    t = pd.concat([eb, sb]).merge(outer, on="source_id")
    t["ratio"] = t.p_out / t.p_in
    print(f"inner+outer pairs (quality): {len(t)} by inner {t.inner_type.value_counts().to_dict()}", flush=True)
    print(f"  ratio 0.95-1.05 (same orbit seen twice): {int(t.ratio.between(0.95, 1.05).sum())}; 1.9-2.1: {int(t.ratio.between(1.9, 2.1).sum())}")
    t["stable"] = (t.ratio >= 5) & ma_stable(t.ratio, t.e_out.fillna(0).clip(0, 0.95))
    c = t[t.stable].copy()
    print(f"triple candidates (ratio >= 5, MA-stable): {len(c)} by inner {c.inner_type.value_counts().to_dict()}, unique sources {c.source_id.nunique()}")

    # C1 scanning-law pile-ups
    for col, lab in (("p_in", "inner"), ("p_out", "outer")):
        x = np.log10(c[col])
        h, edges = np.histogram(x, bins=np.linspace(x.min(), x.max(), 120))
        for P in (62.97, 31.49, 182.6, 365.25):
            k = np.searchsorted(edges, np.log10(P)) - 1
            if 2 <= k < len(h) - 2:
                side = np.mean(np.r_[h[k - 2:k], h[k + 1:k + 3]])
                flag = "PILE-UP" if h[k] > 3 * max(side, 1) else "ok"
                print(f"C1 {lab} period near {P} d: bin {h[k]} vs neighbours {side:.1f} -> {flag}")
    print(f"  inner P quantiles {c.p_in.quantile([.1, .5, .9]).round(2).to_dict()}; outer {c.p_out.quantile([.1, .5, .9]).round(1).to_dict()}")
    save_csv(c, RESULTS / "triples_dr4.csv")
    print("DONE")


if __name__ == "__main__":
    main()
