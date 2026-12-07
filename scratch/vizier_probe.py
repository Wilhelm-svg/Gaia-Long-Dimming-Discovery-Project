"""Which VizieR server answers? (CDS Strasbourg has been offline since Oct 2026; rare_vet got 424/424 errors.)
Test one known star (Gaia BH1 position) against the CDS server and its mirrors."""
import time
import astropy.units as u
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier, conf

c = SkyCoord(262.1712 * u.deg, -0.5809 * u.deg)
for s in ["vizier.cds.unistra.fr", "vizier.cfa.harvard.edu", "vizier.iucaa.in", "vizier.nao.ac.jp", "vizier.china-vo.org"]:
    t0 = time.time()
    try:
        v = Vizier(row_limit=2, timeout=40)
        v.VIZIER_SERVER = s  # conf.server is read once at import, so set the instance attribute
        r = v.query_region(c, radius=3 * u.arcsec)
        print(f"{s}: OK {time.time() - t0:.1f}s, {len(r)} tables", flush=True)
    except Exception as e:
        print(f"{s}: FAIL {time.time() - t0:.1f}s {str(e)[:90]}", flush=True)
print("DONE")
