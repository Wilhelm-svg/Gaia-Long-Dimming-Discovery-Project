"""Trial #53b: vet the RV-supported DR4 compact-companion stars from #53 (results/cc_rv.csv).

1. Validation of our folded K against DR4's own spectroscopic orbits (local copy of NssTwoBodyOrbit,
   data/dr4_nss_orbits.parquet). Pre-registered: for stars with RV_DETECTED and a DR4 orbit with a primary
   semi-amplitude, median |K_ours / K_dr4 - 1| < 0.2 and P_dr4 within 2% of P_phot for >= 70%.
2. Candidates: RV_DETECTED, G_RVS <= 12 (Lobel+2026 artefact boundary), f(M) >= 1 Msun. f(M) is a hard lower
   bound on the companion mass whatever M1 is, so no stellar-mass model is needed (M1 from M_G was clipped at
   1.6 Msun for these mostly evolved stars, which made q_min_rv meaningless).
3. Novelty: SIMBAD (IDIA mirror, 3"), DR4 NSS orbit present or not.
4. Luminous-companion test (Rowan+2024, El-Badry+2022 impostors): a main-sequence companion of >= f(M) >= 1
   Msun is an A/B star, bright in the UV. GALEX NUV (MAST) - G is reported; descriptive only, extinction-limited.
Output: results/cc_vet.csv. Usage: python src/cc_vet.py
"""
import numpy as np
import pandas as pd

from galex import nuv
from novelty import simbad_tap
from tap import DATA, RESULTS, save_csv

SPEC = {"SB1", "AstroSpectroSB1", "EclipsingSpectroSB1", "SB2", "AstroSpectroSB2", "EclipsingSpectroSB2",
        "SB1ScanAngleK1", "SB1ScanAngleK12"}


def simbad(t):
    rows = []
    for i in range(0, len(t), 40):
        c = t.iloc[i:i + 40]
        circ = " OR ".join(f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {3/3600}))" for r in c.itertuples())
        try:
            rows += simbad_tap(f"SELECT main_id, otype, nbref, ra, dec FROM basic WHERE {circ}", timeout=120)
        except Exception as e:  # an ERROR, never "not in SIMBAD"
            print("SIMBAD batch ERROR", str(e)[:100])
            return None
    s = pd.DataFrame(rows)
    out = []
    for r in t.itertuples():
        m = s[np.hypot((s.ra - r.ra) * np.cos(np.radians(r.dec)), s.dec - r.dec) * 3600 < 3] if len(s) else s
        out.append({"source_id": r.source_id, "simbad_id": m.main_id.iloc[0] if len(m) else "",
                    "simbad_otype": m.otype.iloc[0] if len(m) else "", "simbad_nbref": m.nbref.iloc[0] if len(m) else 0})
    return pd.DataFrame(out)


def main():
    t = pd.read_csv(RESULTS / "cc_rv.csv", dtype={"source_id": "int64"})
    nss = pd.read_parquet(DATA / "dr4_nss_orbits.parquet")
    sp = nss[nss.solution_type.isin(SPEC)].sort_values("significance", ascending=False).drop_duplicates("source_id")
    t = t.merge(sp[["source_id", "solution_type", "period", "eccentricity", "semi_amplitude_primary"]]
                .rename(columns={"period": "P_dr4", "eccentricity": "e_dr4", "semi_amplitude_primary": "K_dr4"}),
                on="source_id", how="left")
    t["any_dr4_nss"] = t.source_id.isin(set(nss.source_id))

    v = t[t.rv_detected & t.K_dr4.notna()]
    dk = (v.K / v.K_dr4 - 1).abs()
    pok = ((v.P_dr4 / v.period - 1).abs() < 0.02)
    print(f"VALIDATION: {len(v)} RV_DETECTED stars with a DR4 spectroscopic orbit; median |K/K_dr4 - 1| = "
          f"{dk.median():.3f}; P within 2%: {int(pok.sum())}/{len(v)}; "
          f"{'PASS' if len(v) and dk.median() < 0.2 and pok.mean() >= 0.7 else 'FAIL'}")
    pd.set_option("display.width", 250)
    print(v[["source_id", "period", "P_dr4", "K", "K_dr4", "e_dr4", "solution_type"]].round(3).to_string(index=False))

    c = t[t.rv_detected & (t.grvs <= 12) & (t.f_m >= 1)].copy()
    print(f"\nCANDIDATES (RV_DETECTED, G_RVS <= 12, f(M) >= 1 Msun): {len(c)}")
    s = simbad(c)
    c = c.merge(s, on="source_id", how="left") if s is not None else c.assign(simbad_id="ERROR")
    g = []
    for r in c.itertuples():
        try:
            g.append({"source_id": r.source_id, **nuv(r.ra, r.dec)})
        except Exception as e:
            g.append({"source_id": r.source_id, "n_galex": -1})
    c = c.merge(pd.DataFrame(g), on="source_id", how="left")
    c["nuv_minus_g"] = c.nuv_mag - c.phot_g_mean_mag
    c["abs_g"] = c.phot_g_mean_mag + 5 * np.log10(c.parallax.clip(lower=1e-3) / 100)
    save_csv(c, RESULTS / "cc_vet.csv")
    cols = ["source_id", "period", "phot_g_mean_mag", "grvs", "bp_rp", "abs_g", "parallax_over_error", "ruwe", "n", "K", "chi2_red",
            "f_m", "mod_min_mass_ratio_one_sigma", "nss", "any_dr4_nss", "P_dr4", "K_dr4", "simbad_id", "simbad_otype",
            "simbad_nbref", "nuv_minus_g"]
    print(c.sort_values("f_m", ascending=False)[[x for x in cols if x in c]].round(2).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
