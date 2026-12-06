import requests
from urllib.parse import quote

leads = [(423817344029845632, 13.368083, 56.672482), (190305847655407872, 83.091152, 37.684257),
         (589144993319723520, 141.123888, 9.171586), (984455913547030656, 115.622944, 53.398762),
         (5876039904137191040, 231.665457, -59.491930)]
H = {"User-Agent": "Mozilla/5.0 vetting"}


def get(u, t=40):
    try:
        r = requests.get(u, headers=H, timeout=t)
        return r.status_code, r.text
    except Exception as e:
        return None, repr(e)[:200]


for s, ra, dec in leads:
    print("=====", s)
    coord = quote(f"{ra} {dec:+}")
    for name, u in [
        ("VSX", f"https://vsx.aavso.org/index.php?view=api.list&ra={ra}&dec={dec}&radius=0.0083&format=json"),
        ("ASASSN", f"https://asassn-v3.ifa.hawaii.edu/v3/stars/cone?ra={ra}&dec={dec}&r=10"),
        ("SIMBAD-CDS", f"https://simbad.cds.unistra.fr/simbad/sim-coo?Coord={coord}&Radius=10&Radius.unit=arcsec&output.format=ASCII"),
        ("SIMBAD-HARV", f"https://simbad.harvard.edu/simbad/sim-coo?Coord={coord}&Radius=10&Radius.unit=arcsec&output.format=ASCII"),
    ]:
        c, t = get(u)
        print("--", name, c, u)
        print(t[:2500])
