"""#58 control: how well do DESI DR1 Redrock RVs (c z) agree with Gaia for ordinary, RV-constant stars like
3798169910636154368 (G ~13.3, BP-RP ~1.0, DESI backup program)? If DESI-Gaia differences of ~58 km/s are
common, the #58 mismatch says nothing about the star."""
import sys

import numpy as np

sys.path.insert(0, "src")
import noirlab  # noqa: E402

sql = ("SELECT g.source_id, g.phot_g_mean_mag, g.bp_rp, g.radial_velocity, g.radial_velocity_error, g.rv_amplitude_robust, "
       "z.z, z.zerr, z.zwarn, z.program FROM gaia_dr3.x1p5__gaia_source__desi_dr1__zpix AS x "
       "JOIN gaia_dr3.gaia_source AS g ON g.source_id = x.id1 JOIN desi_dr1.zpix AS z ON z.id = x.id2 "
       "WHERE g.phot_g_mean_mag BETWEEN 12.8 AND 13.8 AND g.bp_rp BETWEEN 0.8 AND 1.2 AND g.rv_amplitude_robust < 10 "
       "AND g.rv_nb_transits >= 8 AND z.spectype = 'STAR' AND z.zwarn = 0 LIMIT 400")
d = noirlab.query(sql, timeout=900)
d["dv"] = d.z * 299792.458 - d.radial_velocity
med = d.dv.median()
mad = 1.4826 * np.median(np.abs(d.dv - med))
print(f"{len(d)} RV-constant stars: DESI - Gaia median {med:+.2f} km/s, robust sigma {mad:.2f}; "
      f"|dv - median| > 58 km/s: {(np.abs(d.dv - med) > 58).sum()}; > 20 km/s: {(np.abs(d.dv - med) > 20).sum()}")
print(d.program.value_counts().to_string())
d.to_csv("results/desi_gaia_rv_zp.csv", index=False)
print("DONE")
