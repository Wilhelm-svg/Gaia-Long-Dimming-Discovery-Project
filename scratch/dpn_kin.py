"""Gaia19dpn kinematics and CMD position (main venv).
- Reads the cached DR4 gaia_source row (data/cache/deep_gsall_3leads.parquet).
- Galactic UVW (astropy, U towards the Galactic centre, no LSR correction and with Schoenrich+2010
  solar motion) for a grid of assumed RVs, since DR4 has no RV for this star.
- CMD: M_G and (BP-RP) with and without GSP-Phot extinction, parallax with and without the DR4
  'tentative_parallax_bias' column applied, versus Mamajek's dwarf sequence (2022.04.16).
Writes scratch/dpn_kin.txt and scratch/_dpn_astrom.json (input for the BANYAN venv script)."""
import json
import numpy as np
import pandas as pd
import astropy.units as u
from astropy.coordinates import SkyCoord, Galactic, Galactocentric, CartesianDifferential

g = pd.read_parquet("data/cache/deep_gsall_3leads.parquet")
s = g[g.source_id == 6099341507268272384].iloc[0]
out = open("scratch/dpn_kin.txt", "w", encoding="utf-8")
p = lambda *a: print(*a, file=out)
keys = ["ra", "dec", "parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error", "ruwe",
        "astrometric_excess_noise", "tentative_parallax_bias", "phot_g_mean_mag", "bp_rp", "radial_velocity",
        "rv_invalid_reason", "rv_expected_sig_to_noise", "non_single_star" if "non_single_star" in g.columns else "ruwe",
        "phot_variable_best_class"]
for k in keys:
    p(f"{k}: {s.get(k)}")
plx, eplx = float(s.parallax), float(s.parallax_error)
bias = float(s.tentative_parallax_bias)
pmra, pmdec = float(s.pmra), float(s.pmdec)
json.dump({"ra": float(s.ra), "dec": float(s.dec), "pmra": pmra, "epmra": float(s.pmra_error), "pmdec": pmdec,
           "epmdec": float(s.pmdec_error), "plx": plx, "eplx": eplx}, open("scratch/_dpn_astrom.json", "w"))

# tangential velocity
d_pc = 1000 / plx
vt = 4.74047 * np.hypot(pmra, pmdec) / 1000 * d_pc
p(f"\nd = {d_pc:.0f} pc (1/plx); d(bias-corrected plx {plx - bias:.4f}) = {1000/(plx-bias):.0f} pc; v_tan = {vt:.1f} km/s")

# UVW (heliocentric, U positive toward GC) for assumed RVs
p("\nHeliocentric UVW (km/s) for assumed RV; add (11.1, 12.24, 7.25) for LSR (Schoenrich+2010)")
for rv in (-60, -40, -20, 0, 20, 40, 60):
    c = SkyCoord(ra=s.ra * u.deg, dec=s.dec * u.deg, distance=d_pc * u.pc, pm_ra_cosdec=pmra * u.mas / u.yr,
                 pm_dec=pmdec * u.mas / u.yr, radial_velocity=rv * u.km / u.s, frame="icrs")
    gal = c.galactic
    v = gal.velocity.d_xyz.to(u.km / u.s).value
    xyz = gal.cartesian.xyz.to(u.pc).value
    p(f"  RV {rv:+4d}: U {v[0]:+7.1f} V {v[1]:+7.1f} W {v[2]:+7.1f} | XYZ (pc) {xyz[0]:.0f} {xyz[1]:.0f} {xyz[2]:.0f}")

# CMD
G, bprp_mean = float(s.phot_g_mean_mag), float(s.bp_rp)
ag, ebr = 0.6151, 0.3194  # DR4 GSP-Phot (ap_xp), cached in deep_apxp_3leads
bprp_base = 18.415 - 16.385  # median DR4 epoch BP and RP before 2019.2 (scratch/dpn_epochs.txt)
for lab, pl in (("raw parallax", plx), ("parallax - tentative_parallax_bias", plx - bias)):
    dm = 5 * np.log10(1000 / pl) - 5
    p(f"\n{lab}: DM {dm:.3f}; M_G (no ext) {G - dm:.2f}; M_G0 (A_G {ag}) {G - dm - ag:.2f}; "
      f"sigma(M_G) from parallax {5/np.log(10)*eplx/pl:.3f}")
p(f"BP-RP: catalogue mean {bprp_mean:.3f}; pre-event epoch median {bprp_base:.3f}; "
  f"dereddened (E(BP-RP) {ebr}) {bprp_mean-ebr:.3f} / {bprp_base-ebr:.3f}")
# Mamajek 2022.04.16 dwarf sequence (Teff, R, Bp-Rp, M_G)
mam = [("K7V", 4100, 0.630, 1.70, 7.57), ("K8V", 3990, 0.615, 1.73, 7.74), ("K9V", 3930, 0.608, 1.79, 8.03),
       ("M0V", 3850, 0.588, 1.84, 8.16), ("M0.5V", 3770, 0.544, 1.97, 8.44), ("M1V", 3660, 0.501, 2.09, 8.82),
       ("M1.5V", 3620, 0.482, 2.13, 8.98), ("M2V", 3560, 0.446, 2.23, 9.29)]
bp = np.array([m[3] for m in mam]); mg = np.array([m[4] for m in mam])
for lab, c in (("mean colour, reddened", bprp_mean), ("baseline colour, reddened", bprp_base),
               ("mean colour, dereddened", bprp_mean - ebr), ("baseline colour, dereddened", bprp_base - ebr)):
    p(f"  MS M_G at BP-RP {c:.2f} ({lab}): {np.interp(c, bp, mg):.2f}")
out.close()
