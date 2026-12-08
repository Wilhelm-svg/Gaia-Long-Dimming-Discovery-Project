"""Trial #54: dark-companion triage of all DR4 astrometric orbits (local copies of NssTwoBodyOrbit and
NssMasses from the bulk CDN; scratch/nss_astro_scan.py).

Method copied from what worked on DR3 (Shahaf+2019 triage; Shahaf+2023/2024 WD and NS companions; El-Badry
Gaia BH1-3), kept to one quantity. The photocentre orbit alpha (mas), parallax (mas) and period give the
astrometric mass function f_ast = (alpha/parallax)^3 / P_yr^2 = M2^3 / (M1 + M2)^2 (Msun), exact if the
companion is dark and a lower bound on M2 if it is luminous (light from the companion shrinks the photocentre
orbit). M1 from DR4 NssMasses (m1) when present, else a main-sequence M_G relation (rv_rank.m1_from_mg).
M2_dark solves M2^3 / (M1 + M2)^2 = f_ast.
Classes (for M1 <= 1.5 Msun main-sequence-like primaries, M_G > 2.5, where a companion as massive as M2 would
be as bright or brighter than the primary if it were a normal star):
  BH_CANDIDATE M2 >= 3; NS_CANDIDATE 1.3 <= M2 < 3 and M2 > M1; WD_LIKE M2 > M1 and M2 < 1.3 (Shahaf class III-like).
Quality (pre-registered): significance (alpha / sigma_alpha) >= 20, parallax / error >= 20, period < 3000 d,
solution_type Orbital or AstroSpectroSB1.
Pre-registered validation (docs/trial_log.md #54): Gaia BH1, BH2 and BH3 must be BH_CANDIDATE if they have a DR4
orbit in these classes (BH3's primary is a giant: M_G check skipped for the controls).
Output: results/astro_triage.csv (all classified non-luminous-compatible rows) and printed summary.
"""
import numpy as np
import pandas as pd

from rv_rank import m1_from_mg
from tap import DATA, RESULTS, query, save_csv

CONTROLS = {"Gaia BH1": 4373465352415301632, "Gaia BH2": 5870569352746779008, "Gaia BH3": 4318465066420528000}
G_ZP = 25.6874  # Gaia G zero point (DR3/DR4 Vega), G = -2.5 log10(flux) + ZP


def m2_dark(f, m1):
    m2 = np.maximum(f, 0.05)
    for _ in range(100):  # fixed point of M2 = (f (M1 + M2)^2)^(1/3)
        m2 = (f * (m1 + m2) ** 2) ** (1 / 3)
    return m2


def main():
    a = pd.read_parquet(DATA / "dr4_nss_astro.parquet")
    m = pd.read_parquet(DATA / "dr4_nss_masses.parquet").drop_duplicates("source_id")
    n0 = len(a)
    a = a.merge(m[["source_id", "m1", "m2", "m2_lower", "fluxratio", "combination_method"]].rename(
        columns={"m2": "m2_dpac", "m2_lower": "m2_dpac_lower"}), on="source_id", how="left")
    a["gmag"] = -2.5 * np.log10(a.ref_flux_g) + G_ZP
    a["abs_g"] = a.gmag + 5 * np.log10(a.parallax.clip(lower=1e-3) / 100)
    a["P_yr"] = a.period / 365.25
    a["f_ast"] = (a.semi_major_axis / a.parallax) ** 3 / a.P_yr ** 2
    a["m1_used"] = a.m1.where(a.m1.notna() & (a.m1 > 0), m1_from_mg(a.abs_g))
    a["m1_src"] = np.where(a.m1.notna() & (a.m1 > 0), "dpac", "MG")
    a["M2_dark"] = m2_dark(a.f_ast, a.m1_used)
    ctrl = a[a.source_id.isin(CONTROLS.values())]
    print("CONTROLS:")
    pd.set_option("display.width", 250)
    print(ctrl[["source_id", "solution_type", "period", "semi_major_axis", "parallax", "significance", "abs_g", "m1_used",
                "f_ast", "M2_dark", "m2_dpac"]].round(3).to_string(index=False))
    ok_ctrl = (ctrl.M2_dark >= 3).sum()
    print(f"VALIDATION: {ok_ctrl}/{len(ctrl)} BH controls with a DR4 astrometric orbit have M2_dark >= 3 "
          f"({'PASS' if len(ctrl) and ok_ctrl == len(ctrl) else 'FAIL or no controls'}); "
          f"missing: {[k for k, v in CONTROLS.items() if v not in set(a.source_id)]}")
    q = a[(a.significance >= 20) & (a.parallax / a.parallax_error >= 20) & (a.period < 3000)].copy()
    # ref_flux_g is empty for these solutions (DR4 fills it only for VIM fits), so M_G comes from gaia_source,
    # fetched only for the shortlist (progressive filtering): DPAC m1 <= 1.5 and M2_dark > m1
    sl = q[(q.m1_src == "dpac") & (q.m1_used <= 1.5) & (q.M2_dark > q.m1_used)].copy()
    print(f"shortlist (DPAC m1 <= 1.5, M2_dark > m1): {len(sl):,}", flush=True)
    phot = []
    ids = sl.source_id.tolist()
    for i in range(0, len(ids), 1999):  # 1999, not 2000: tap.query rejects exactly 2,000 rows as a likely row cap
        chunk = ",".join(map(str, ids[i:i + 1999]))
        phot.append(query(f"SELECT source_id, phot_g_mean_mag AS g, bp_rp, ruwe FROM gaiadr4.gaia_source "
                          f"WHERE source_id IN ({chunk})", name=f"triage54_phot_{i}", timeout=300))
    ph = pd.concat(phot, ignore_index=True) if phot else pd.DataFrame(columns=["source_id", "g", "bp_rp", "ruwe"])
    sl = sl.drop(columns=["gmag", "abs_g"]).merge(ph, on="source_id", how="left")
    sl["gmag"] = sl.g
    sl["abs_g"] = sl.g + 5 * np.log10(sl.parallax / 100)
    print(f"photometry for {sl.gmag.notna().sum():,} of {len(sl):,}", flush=True)
    save_csv(sl, RESULTS / "astro_shortlist.csv")  # whole shortlist incl. evolved primaries (#67 uses M_G <= 2.5)
    ms = sl[(sl.abs_g > 2.5)].copy()
    ms["cls"] = np.select([ms.M2_dark >= 3, (ms.M2_dark >= 1.3) & (ms.M2_dark > ms.m1_used), ms.M2_dark > ms.m1_used],
                          ["BH_CANDIDATE", "NS_CANDIDATE", "WD_LIKE"], "LUMINOUS_OK")
    print(f"\n{n0:,} astrometric orbits; {len(q):,} pass quality; {len(ms):,} shortlisted main-sequence-like primaries")
    print(ms.cls.value_counts().to_string())
    out = ms[ms.cls != "LUMINOUS_OK"].sort_values("M2_dark", ascending=False)
    save_csv(out, RESULTS / "astro_triage.csv")
    cols = ["source_id", "solution_type", "period", "eccentricity", "semi_major_axis", "significance", "parallax", "gmag", "abs_g", "bp_rp", "ruwe",
            "m1_used", "m1_src", "f_ast", "M2_dark", "m2_dpac", "fluxratio", "combination_method", "cls"]
    print(out[out.cls.isin(["BH_CANDIDATE", "NS_CANDIDATE"])][cols].head(60).round(3).to_string(index=False))
    print("DONE")


if __name__ == "__main__":
    main()
