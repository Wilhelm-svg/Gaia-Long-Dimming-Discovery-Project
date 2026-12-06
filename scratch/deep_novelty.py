"""Deep-dive novelty checks for the three leads (2026-12-07): SIMBAD TAP cones (CDS and Harvard),
Sesame by Gaia DR3 id, VSX, Gaia DR4 context (DR3 id, astrometry, RV, NSS). Output: scratch/deep_novelty.txt"""
import sys, json, time
sys.path.insert(0, "src")
import requests
from tap import query

LEADS = {"Gaia19dpn": (6099341507268272384, 216.992252, -44.891537),
         "Gaia19bis": (5952026151942675328, 261.180478, -45.750697),
         "Gaia17akq": (5959498364248569088, 260.52216, -42.45834)}
out = open("scratch/deep_novelty.txt", "w", encoding="utf-8")
def p(*a):
    print(*a, file=out, flush=True)

SIMBADS = ["https://simbad.cds.unistra.fr/simbad/sim-tap/sync", "https://simbad.harvard.edu/simbad/sim-tap/sync"]
for name, (sid, ra, dec) in LEADS.items():
    p(f"\n===== {name} {sid} {ra} {dec}")
    q = (f"SELECT b.main_id, b.otype, b.nbref, b.ra, b.dec, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', {ra}, {dec}))*3600 AS sep "
         f"FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', {ra}, {dec}, {10/3600})) = 1 ORDER BY sep")
    for url in SIMBADS:
        try:
            r = requests.get(url, timeout=60, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q})
            p(f"SIMBAD {url} HTTP {r.status_code}\n{r.text[:2000]}")
            if r.ok and "main_id" in r.text:
                lines = r.text.strip().splitlines()[1:]
                for l in lines:
                    mid = l.split(",")[0].strip('"')
                    q2 = f"SELECT id FROM ident AS i JOIN basic AS b ON i.oidref = b.oid WHERE b.main_id = '{mid}'"
                    r2 = requests.get(url, timeout=60, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q2})
                    p(f"  idents of {mid}: {r2.text.strip().replace(chr(10), ' | ')[:1500]}")
                    q3 = (f"SELECT r.bibcode FROM has_ref AS h JOIN basic AS b ON h.oidref = b.oid JOIN ref AS r ON h.oidbibref = r.oidbib "
                          f"WHERE b.main_id = '{mid}'")
                    r3 = requests.get(url, timeout=60, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q3})
                    p(f"  refs of {mid}: {r3.text.strip().replace(chr(10), ' | ')[:1500]}")
                break
        except Exception as e:
            p(f"SIMBAD {url} ERROR {str(e)[:200]}")
    try:
        r = requests.get("https://vsx.aavso.org/index.php", timeout=60, params={"view": "api.list", "ra": ra, "dec": dec, "radius": 10/3600, "format": "json"})
        p(f"VSX 10\": {r.text[:1500]}")
    except Exception as e:
        p(f"VSX ERROR {e}")

# Gaia DR4 context
ids = ",".join(str(v[0]) for v in LEADS.values())
for tag, adql in [
    ("dr3", f"SELECT source_id, dr3_source_id, angular_distance, magnitude_difference, probable_match FROM gaiadr4.dr3_neighbourhood WHERE source_id IN ({ids})"),
    ("gs", f"SELECT source_id, ra, dec, l, b, parallax, parallax_error, pmra, pmra_error, pmdec, pmdec_error, radial_velocity, radial_velocity_error, ruwe, phot_g_mean_mag, bp_rp, non_single_star, ipd_frac_multi_peak, ipd_gof_harmonic_amplitude FROM gaiadr4.gaia_source WHERE source_id IN ({ids})"),
    ("nss2b", f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})"),
    ("nssacc", f"SELECT * FROM gaiadr4.nss_acceleration_astro WHERE source_id IN ({ids})"),
]:
    try:
        d = query(adql, name=f"deep_{tag}_3leads", retries=2)
        p(f"\n--- DR4 {tag}: {len(d)} rows\n{d.to_string()}")
    except Exception as e:
        p(f"\n--- DR4 {tag}: ERROR {str(e)[:400]}")
out.close()
