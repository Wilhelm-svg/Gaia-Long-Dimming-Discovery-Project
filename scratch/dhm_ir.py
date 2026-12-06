"""Gaia20dhm: AllWISE W1-W4 (IR excess = disc/YSO?), NEOWISE with the trial-#40 nearest-detection fix,
and Gaia DR4 neighbours within 15" (who else is in the WISE/ASAS-SN beam)."""
import sys
sys.path.insert(0, "src")
import numpy as np
from tap import query
from wise import allwise, blended, neowise

SID, RA, DEC = 5923890272191591680, 256.204945, -53.388524
print("AllWISE:", allwise(SID, RA, DEC))
d = neowise(SID, RA, DEC)
print("NEOWISE exposures", len(d), "blended", blended(d), "max sep", round(d.sep.max(), 2))
d = d[(d.qual_frame > 0) & d.w1mpro.notna()]
d["v"] = ((1858.87 + d.mjd / 365.25) * 2).round() / 2
print(d.groupby("v")[["w1mpro", "w2mpro"]].median().round(3).assign(w12=lambda x: (x.w1mpro - x.w2mpro).round(3)).to_string())
nb = query(f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax FROM gaiadr4.gaia_source "
           f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{15/3600}))", name="dhm_nb15")
nb["sep"] = np.hypot((nb.ra - RA) * np.cos(np.radians(DEC)), nb.dec - DEC) * 3600
print(nb.sort_values("sep").round(3).to_string())
print("DONE")
