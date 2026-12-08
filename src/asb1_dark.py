"""Trial #75: dark companions among DR4 AstroSpectroSB1 (ASB1) solutions, pre-registered before the selection ran.
#54-#64 used Orbital solutions only, so 253,233 ASB1 orbits were never tested. #73 showed that in ASB1 the ratio
R = |K| / K_pred(photocentre, dark) is free (spread 0.14 > errors 0.085) and grows with companion light
(median R 0.99 at DPAC flux ratio < 0.05, 2.4 at > 0.3); Gaia BH3 gives R = 0.98.

Physics (same argument as #64): a main-sequence companion heavier than a main-sequence primary would outshine
it, so M2_dark > M1 plus R ~ 1 (no companion light) points to a compact companion. Rules learned since #64:
M1 = DPAC m1_upper (#74: M2 > M1 is not robust with the nominal m1), and the twin-triple test is reported.

Selection (all pre-registered): ASB1; significance >= 20; parallax/error >= 20; P < 1500 d; main-sequence host
M_G > 4 (BP-RP) - 1.5 and M_G > 2.5; M2_dark(m1_upper) > m1_upper.
Verdicts: DARK if R < 1.3 and R - 1 < 2 sR; LUMINOUS if R - 1 > 3 sR; else UNCLEAR.
Controls: (1) DPAC DR4 BH table members with ASB1 solutions must be DARK; (2) negative control: ASB1 rows passing
the same quality and main-sequence cuts with DPAC flux ratio > 0.3 (luminous companions): DARK fraction < 5%.
Output: results/asb1_dark.csv. Usage: python src/asb1_dark.py"""
import numpy as np
import pandas as pd
from tap import RESULTS, query, save_csv


def m2_dark(M1, f):
    M2 = np.geomspace(0.01, 80, 6000)
    return np.interp(f, M2 ** 3 / (M1 + M2) ** 2, M2)


def verdict(R, sR):
    return np.where((R < 1.3) & (R - 1 < 2 * sR), "DARK", np.where(R - 1 > 3 * sR, "LUMINOUS", "UNCLEAR"))


def main():
    a = pd.read_parquet(RESULTS.parent / "data" / "dr4_asb1.parquet")
    m = pd.read_parquet(RESULTS.parent / "data" / "dr4_nss_masses.parquet", columns=["source_id", "m1_upper"]).drop_duplicates("source_id")
    a = a.merge(m, on="source_id", how="left")
    q = a[(a.significance >= 20) & (a.parallax / a.parallax_error >= 20) & (a.period < 1500) & a.m1.notna()].copy()
    f = (q.semi_major_axis / q.parallax) ** 3 / (q.period / 365.25) ** 2
    q["M2_dark"] = [m2_dark(x, y) for x, y in zip(q.m1, f)]
    q["M2_dark_up"] = [m2_dark(x, y) for x, y in zip(q.m1_upper, f)]
    bh = query("SELECT source_id FROM gaiadr4.bh_two_body_orbit", name="bh_table_ids")
    # photometry only where needed: the mass-selected rows, a 2,000 sample of luminous controls, the BH-table rows
    lum = q[q.fluxratio > 0.3]
    need = (q.M2_dark_up > q.m1_upper) | q.source_id.isin(lum.sample(min(2000, len(lum)), random_state=75).source_id) \
        | q.source_id.isin(bh.source_id)
    print(f"ASB1 {len(a)}; quality {len(q)}; photometry for {int(need.sum())}", flush=True)
    q = q[need].copy()
    ids = q.source_id.tolist()
    ph = pd.concat([query("SELECT source_id, phot_g_mean_mag, bp_rp FROM gaiadr4.gaia_source WHERE source_id IN ("
                          + ",".join(map(str, ids[i:i + 1999])) + ")", name=f"asb1_phot_{i}_{len(ids)}")
                    for i in range(0, len(ids), 1999)])
    q = q.merge(ph, on="source_id", how="left")
    q["abs_g"] = q.phot_g_mean_mag + 5 * np.log10(q.parallax / 100)
    q["ms"] = (q.abs_g > 4 * q.bp_rp - 1.5) & (q.abs_g > 2.5)
    q["verdict"] = verdict(q.R, q.sR)
    c1 = q[q.source_id.isin(bh.source_id)]
    print(f"CONTROL 1 (DPAC BH table, ASB1, quality): n {len(c1)}, verdicts {c1.verdict.value_counts().to_dict()}")
    c2 = q[q.ms & (q.fluxratio > 0.3)]
    print(f"CONTROL 2 (flux ratio > 0.3, MS): n {len(c2)}, DARK fraction {(c2.verdict == 'DARK').mean():.3f} (must be < 0.05)")
    s = q[q.ms & (q.M2_dark_up > q.m1_upper)].copy()
    s["in_bh_table"] = s.source_id.isin(bh.source_id)
    print(f"selected (MS, M2_dark(m1_upper) > m1_upper): {len(s)}; verdicts {s.verdict.value_counts().to_dict()}")
    d = s[s.verdict == "DARK"]
    print(f"DARK: {len(d)}; M2_dark_up {d.M2_dark_up.describe().round(2).to_dict()}; in BH table {int(d.in_bh_table.sum())}")
    print(f"  M2 bins (dark): <1.0 {int((d.M2_dark_up < 1).sum())}, 1.0-1.3 {int(d.M2_dark_up.between(1, 1.3).sum())}, "
          f"1.3-3 {int(d.M2_dark_up.between(1.3, 3).sum())}, >= 3 {int((d.M2_dark_up >= 3).sum())}")
    save_csv(s, RESULTS / "asb1_dark.csv")
    print("DONE")


if __name__ == "__main__":
    main()
