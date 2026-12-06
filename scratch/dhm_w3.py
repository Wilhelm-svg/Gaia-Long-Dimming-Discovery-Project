"""Is Gaia20dhm's AllWISE W3 excess (W1-W3 = 2.07, S/N 7.2) real? AllWISE contamination flags,
profile-fit chi2, extendedness, and the same numbers for every AllWISE source within 60" (a plane
background that lifts W3 everywhere would show in the neighbours too)."""
import sys
sys.path.insert(0, "src")
import numpy as np
from tap import query
from wise import IRSA

RA, DEC = 256.204945, -53.388524
q = (f"SELECT designation, ra, dec, w1mpro, w2mpro, w3mpro, w4mpro, w3snr, w3rchi2, w1rchi2, cc_flags, ext_flg, "
     f"nb, na, ph_qual, w3sat FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS', ra, dec), "
     f"CIRCLE('ICRS', {RA}, {DEC}, {60/3600})) = 1")
d = query(q, name="dhm_allwise60", service=IRSA, retries=2, timeout=180)
d["sep"] = np.hypot((d.ra - RA) * np.cos(np.radians(DEC)), d.dec - DEC) * 3600
d["w13"] = d.w1mpro - d.w3mpro
print(d.sort_values("sep")[["designation", "sep", "w1mpro", "w3mpro", "w13", "w3snr", "w3rchi2", "cc_flags",
                              "ext_flg", "nb", "ph_qual"]].round(2).to_string())
ok = d[(d.sep > 5) & (d.w3snr > 3)]
print("neighbours with W3 S/N > 3:", len(ok), "of", len(d) - 1, "; their median W1-W3", round(ok.w13.median(), 2))
print("DONE")
