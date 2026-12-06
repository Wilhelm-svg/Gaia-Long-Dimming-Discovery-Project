"""GALEX GUVcat (VizieR II/335/gufcat, Harvard mirror) cone 5" around Gaia19apf and Gaia17akq. Output scratch/kb07_galex_out.txt"""
import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier
out = open("scratch/kb07_galex_out.txt", "w")
v = Vizier(columns=["**", "+_r"], row_limit=10, timeout=180, vizier_server="vizier.cfa.harvard.edu")
for name, ra, dec in [("Gaia19apf", 181.04791, -49.82992), ("Gaia17akq", 260.52216, -42.45834), ("Gaia19dss", 286.03471, 2.14247)]:
    try:
        r = v.query_region(SkyCoord(ra, dec, unit="deg"), radius=5 * u.arcsec, catalog="II/335/galex_ais")
        if len(r) == 0:
            out.write(f"{name}: no GUVcat source within 5 arcsec\n")
        for t in r:
            d = t.to_pandas()
            cols = [c for c in d.columns if c in ("_r", "FUVmag", "e_FUVmag", "NUVmag", "e_NUVmag", "Fafl", "Nafl", "fexpt", "nexpt", "GUVcat")]
            out.write(f"{name}:\n{d[cols].to_string()}\n")
    except Exception as e:
        out.write(f"{name}: ERROR {str(e)[:200]}\n")
out.close()
print("DONE")
