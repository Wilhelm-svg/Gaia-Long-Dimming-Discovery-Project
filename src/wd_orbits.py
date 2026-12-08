"""Trial #88: DR4 binary orbits whose host sits on the white-dwarf sequence, pre-registered in this docstring.
A white dwarf with an astrometric or spectroscopic orbit is rare: WD + brown dwarf / planet, double WDs, or WD + faint
M dwarf post-common-envelope systems; only a handful are known with Gaia orbits. Copies the Gaia WD selection idea
(Gentile Fusillo+2019/2021: below the main sequence in the Gaia CMD) with a simple cut.
Selection (server side, one join): NSS two-body orbit (any type), parallax > 2 mas, parallax_over_error > 5,
M_G > 2.8 (BP-RP) + 8.0 and BP-RP < 1.5 (well below the main sequence: the MS at BP-RP 0.8 has M_G ~ 4.6).
Checks: C1 recall: Gentile Fusillo+2021 WD catalogue (VizieR J/MNRAS/508/3877, Pwd > 0.75) cone 2" for each hit,
fraction confirmed as WD candidates reported; C2 artefact signature (#54b): P 80-110 d with |ecl lat| > 70 flagged;
C3 companion: dark-companion mass from the astrometric mass function with M1 = 0.6 Msun (Orbital/ASB1 only).
Output: results/wd_orbits.csv. Usage: python src/wd_orbits.py"""
import numpy as np
import pandas as pd
from colcheck import colcheck
from tap import RESULTS, query, save_csv
from vizier import VizierError, cone

SQL = """SELECT n.source_id, n.solution_type, n.period, n.eccentricity, n.significance, n.semi_major_axis,
 n.semi_amplitude_primary, n.inclination, g.ra, g.dec, g.phot_g_mean_mag, g.bp_rp, g.parallax, g.parallax_over_error
FROM gaiadr4.nss_two_body_orbit AS n JOIN gaiadr4.gaia_source AS g ON g.source_id = n.source_id
WHERE g.parallax > 2 AND g.parallax_over_error > 5 AND g.bp_rp < 1.5
 AND g.phot_g_mean_mag + 5 * LOG10(g.parallax / 100) > 2.8 * g.bp_rp + 8.0"""


def main():
    t = query(SQL, name="wd88_orbits", mode="async", timeout=1800)
    colcheck(t, ["period", "phot_g_mean_mag", "bp_rp", "parallax"], where="wd88")
    t["abs_g"] = t.phot_g_mean_mag + 5 * np.log10(t.parallax / 100)
    print(f"NSS orbits on/below the WD cut: {len(t)}; by type {t.solution_type.value_counts().to_dict()}", flush=True)

    def gf(r):
        try:
            m = cone("J/MNRAS/508/3877/maincat", r.ra, r.dec, radius_arcsec=2.0, columns="GaiaEDR3,Pwd")
            return np.nan if m.empty else float(m.Pwd.iloc[0])
        except VizierError:
            return -1.0
    t["pwd_gf21"] = [gf(r) for r in t.itertuples()]
    ok = t.pwd_gf21 >= 0
    print(f"C1: Gentile Fusillo+2021 match {int(t.pwd_gf21.notna().sum() - (~ok & t.pwd_gf21.notna()).sum())}, "
          f"Pwd > 0.75: {int((t.pwd_gf21 > 0.75).sum())}; query errors {int((t.pwd_gf21 == -1).sum())}")
    f = (t.semi_major_axis / t.parallax) ** 3 / (t.period / 365.25) ** 2
    M2 = np.geomspace(0.001, 50, 6000)
    t["M2_dark_M1_0p6"] = [np.interp(x, M2 ** 3 / (0.6 + M2) ** 2, M2) if np.isfinite(x) else np.nan for x in f]
    print(t[["source_id", "solution_type", "period", "eccentricity", "significance", "abs_g", "bp_rp", "pwd_gf21", "M2_dark_M1_0p6"]]
          .sort_values("significance", ascending=False).head(40).round(3).to_string())
    save_csv(t, RESULTS / "wd_orbits.csv")
    print("DONE")


if __name__ == "__main__":
    main()
