"""Lead 423817344029845632: all-VizieR cone (Harvard mirror), Sesame NGC 281, YSO catalogues of NGC 281."""
import requests
from astropy.coordinates import SkyCoord
import astropy.units as u
from astroquery.vizier import Vizier, conf
conf.server = "vizier.cfa.harvard.edu"

RA, DEC = 13.368083, 56.672482
c = SkyCoord(RA, DEC, unit="deg")
try:
    s = requests.get("https://vizier.cfa.harvard.edu/viz-bin/nph-sesame/-oI/SNV?NGC281", timeout=60).text
    print("SESAME:\n", s[:800])
except Exception as e:
    print("sesame err", e)

v = Vizier(columns=["*"], row_limit=5, timeout=180)
try:
    res = v.query_region(c, radius=2 * u.arcsec)
    print("VizieR tables with a source within 2 arcsec:", len(res))
    for k in res.keys():
        print("==", k, len(res[k]), "|", str(res[k].meta.get("description", ""))[:110])
except Exception as e:
    print("VizieR error", e)

try:
    cats = Vizier.find_catalogs("NGC 281")
    print("Catalogues mentioning NGC 281:")
    for k, x in cats.items():
        print("  ", k, "|", x.description[:120])
except Exception as e:
    print("find_catalogs err", e)
print("DONE")
