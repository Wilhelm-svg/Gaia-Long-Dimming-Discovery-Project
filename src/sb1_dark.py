"""Trial #76: compact-companion candidates from DR4 SB1 orbits (spectroscopic only, no astrometric orbit),
pre-registered in this docstring before the selection ran.

Physics (inclination-free, the classic mass-function argument): f(M) = 1.0361e-7 (1-e^2)^1.5 K^3 P_d Msun
= M2^3 sin^3 i/(M1+M2)^2. If M2 <= M1 then f <= M1/4, so f(M) > M1/4 means M2 > M1 for any inclination.
A main-sequence companion heavier than a main-sequence primary would outshine it (and make an SB2), so the
companion is compact or an inner pair. M1 = DPAC m1_upper (#74 lesson).
Size check (scratch/_sb1_size.py): 4,465 of 356,545 SB1 orbits have f(M) > m1_upper/4.

Selection: SB1 (not ORBITAL_SB1: those have astrometric orbits and were covered by #54-#64); f > m1_upper/4;
G_RVS <= 12 (#44c, Lobel+2026 RV artefacts above it); parallax/error >= 10; main-sequence host
M_G > 4 (BP-RP) - 1.5 and M_G > 2.5; 1 < P < 2000 d.
Light test (from #74d): Delta M_G = M_G - M_G,MS(BP-RP) (Pecaut & Mamajek locus), only for parallax > 3 mas
(d < 330 pc, little dust, E = 0). A main-sequence companion with M2 > M1 lifts the system >= 0.75 mag above the
locus. NO_EXTRA_LIGHT if Delta M_G > -0.3; EXTRA_LIGHT if < -0.6; else UNCLEAR; NO_TEST if parallax <= 3.
Baseline (must differ, else the test is uninformative): SB1s passing the same quality and distance cuts with
f(M) < 0.01 Msun (light companions); report the NO_EXTRA_LIGHT fraction of both.
Output: results/sb1_dark.csv. Usage: python src/sb1_dark.py"""
import numpy as np
import pandas as pd
from tap import DATA, RESULTS, query, save_csv


def ms_locus():
    lines = open(DATA / "cache" / "eem_dwarf_2022.txt", encoding="utf-8").read().splitlines()
    hdr, rows = None, []
    for ln in lines:
        if ln.startswith("#SpT"):
            if hdr:
                break
            hdr = ln[1:].split()
            continue
        if hdr and ln.strip() and not ln.startswith("#"):
            tok = ln.split()
            if len(tok) == len(hdr):
                rows.append(dict(zip(hdr, tok)))
    d = pd.DataFrame(rows)
    for c in ("M_G", "Bp-Rp", "Msun"):
        d[c] = pd.to_numeric(d[c].str.rstrip(":*"), errors="coerce")
    d = d.dropna(subset=["M_G", "Bp-Rp", "Msun"]).sort_values("Bp-Rp")
    return d[(d.Msun >= 0.08) & (d.Msun <= 2.8)]


def phot(ids, tag):
    # G_RVS from all_source_rvs.external_apparent_grvs, as #55 (cc_rvtest): gaia_source.grvs_mag is a different,
    # mostly empty quantity in DR4 (first #76 run: null for 40-70%, kept 2 of 4,465; our bug, caught by the count)
    return pd.concat([query("SELECT g.source_id, g.ra, g.dec, g.phot_g_mean_mag, g.bp_rp, r.external_apparent_grvs AS grvs_mag, "
                            "g.parallax, g.parallax_error, g.ruwe FROM gaiadr4.gaia_source AS g "
                            "LEFT JOIN gaiadr4.all_source_rvs AS r ON r.source_id = g.source_id WHERE g.source_id IN ("
                            + ",".join(map(str, ids[i:i + 1999])) + ")",
                            name=f"sb1d2_{tag}_{i}_{len(ids)}") for i in range(0, len(ids), 1999)], ignore_index=True)


def light(d, L):
    d["abs_g"] = d.phot_g_mean_mag + 5 * np.log10(d.parallax / 100)
    d["dMG"] = d.abs_g - np.interp(d.bp_rp, L["Bp-Rp"], L.M_G)
    d["light"] = np.where(d.parallax <= 3, "NO_TEST", np.where(d.dMG > -0.3, "NO_EXTRA_LIGHT",
                          np.where(d.dMG < -0.6, "EXTRA_LIGHT", "UNCLEAR")))
    return d


def cuts(d):
    return d[(d.grvs_mag <= 12) & (d.parallax / d.parallax_error >= 10) & (d.abs_g > 4 * d.bp_rp - 1.5)
             & (d.abs_g > 2.5) & d.period.between(1, 2000)]


def main():
    L = ms_locus()
    o = pd.read_parquet(DATA / "dr4_nss_orbits.parquet")
    s = o[o.solution_type == "SB1"].copy()
    m = pd.read_parquet(DATA / "dr4_nss_masses.parquet").drop_duplicates("source_id")[["source_id", "m1", "m1_upper", "combination_method"]]
    s = s.merge(m, on="source_id", how="left")
    s = s[s.combination_method == "SB1_M1"]
    s["fM"] = 1.0361e-7 * (1 - s.eccentricity.fillna(0) ** 2) ** 1.5 * s.semi_amplitude_primary.abs() ** 3 * s.period
    c = s[s.fM > s.m1_upper / 4]
    b = s[s.fM < 0.01].sample(4000, random_state=76)
    c = light(c.merge(phot(c.source_id.tolist(), "c"), on="source_id"), L)
    b = light(b.merge(phot(b.source_id.tolist(), "b"), on="source_id"), L)
    c, b = cuts(c), cuts(b)
    print(f"SB1_M1 {len(s)}; f > m1_upper/4 after cuts: {len(c)}; baseline after cuts: {len(b)}", flush=True)
    for lab, d in (("candidates", c), ("baseline f<0.01", b)):
        t = d[d.light != "NO_TEST"]
        print(f"  {lab}: light verdicts {d.light.value_counts().to_dict()}; NO_EXTRA_LIGHT fraction of tested "
              f"{(t.light == 'NO_EXTRA_LIGHT').mean():.2f}; median dMG {t.dMG.median():+.2f}")
    print(f"  candidates: fM {c.fM.describe().round(2).to_dict()}")
    print(f"  P bins: <10 d {int((c.period < 10).sum())}, 10-100 {int(c.period.between(10, 100).sum())}, "
          f"100-1000 {int(c.period.between(100, 1000).sum())}, >1000 {int((c.period > 1000).sum())}")
    save_csv(c, RESULTS / "sb1_dark.csv")
    save_csv(b, RESULTS / "sb1_dark_baseline.csv")
    print("DONE")


if __name__ == "__main__":
    main()
