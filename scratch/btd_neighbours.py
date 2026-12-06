"""Gaia23btd: Gaia DR4 neighbours within 20" and the expected depth dilution in a 16" (ASAS-SN-like)
aperture: if the target fades by 2.05 mag in G while neighbours stay constant, the blended depth is
-2.5 log10((f_t*10^(-0.4*2.05) + f_n) / (f_t + f_n))."""
import sys
sys.path.insert(0, "src")
import numpy as np
from tap import query

RA, DEC, SID = None, None, 5931782154434729600
t = query(f"SELECT ra, dec FROM gaiadr4.gaia_source WHERE source_id = {SID}", name="btd_pos")
RA, DEC = float(t.ra[0]), float(t.dec[0])
nb = query(f"SELECT source_id, ra, dec, phot_g_mean_mag AS g, bp_rp FROM gaiadr4.gaia_source WHERE "
           f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{20/3600}))", name="btd_nb20")
nb["sep"] = np.hypot((nb.ra - RA) * np.cos(np.radians(DEC)), nb.dec - DEC) * 3600
nb = nb.sort_values("sep")
print(nb.round(3).head(15).to_string())
ft = 10 ** (-0.4 * nb.g[nb.source_id == SID].iloc[0])
for rad in (2, 5, 8, 16):
    fn = (10 ** (-0.4 * nb.g[(nb.sep < rad) & (nb.source_id != SID)])).sum()
    d = -2.5 * np.log10((ft * 10 ** (-0.4 * 2.05) + fn) / (ft + fn))
    print(f'radius {rad}": neighbour/target flux {fn / ft:.2f} -> blended depth {d:.2f} mag (true 2.05)')
print("DONE")
