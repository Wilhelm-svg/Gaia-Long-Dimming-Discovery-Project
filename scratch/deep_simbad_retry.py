"""Retry SIMBAD for the three leads: Sesame by Gaia DR3 id, 2MASS id and alert name (Harvard and CDS
Sesame), then the Harvard SIMBAD TAP 10" cone with a 180 s timeout. Output: scratch/deep_simbad_retry.txt"""
import requests

LEADS = {"Gaia19dpn": (6099341507268272384, "14275816-4453295", 216.992252, -44.891537),
         "Gaia19bis": (5952026151942675328, "17244331-4545025", 261.180478, -45.750697),
         "Gaia17akq": (5959498364248569088, None, 260.52216, -42.45834)}
SES = ["https://vizier.cfa.harvard.edu/viz-bin/nph-sesame/-oI/S", "https://cds.unistra.fr/cgi-bin/nph-sesame/-oI/S"]
out = open("scratch/deep_simbad_retry.txt", "w", encoding="utf-8")
for lead, (sid, tm, ra, dec) in LEADS.items():
    out.write(f"\n===== {lead}\n")
    names = [f"Gaia DR3 {sid}", lead] + ([f"2MASS J{tm}"] if tm else [])
    for base in SES:
        for n in names:
            try:
                r = requests.get(f"{base}?{requests.utils.quote(n)}", timeout=60)
                t = r.text.strip().replace("\n", " | ")
                out.write(f"  Sesame {base.split('/')[2]} '{n}': HTTP {r.status_code}: {t[:400]}\n")
            except Exception as e:
                out.write(f"  Sesame {base.split('/')[2]} '{n}': ERROR {str(e)[:120]}\n")
            out.flush()
    q = (f"SELECT main_id, otype, nbref, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec}))*3600 AS sep "
         f"FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {10/3600})) = 1")
    try:
        r = requests.get("https://simbad.harvard.edu/simbad/sim-tap/sync", timeout=180,
                         params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q})
        out.write(f"  SIMBAD Harvard TAP 10\": HTTP {r.status_code}: {r.text[:600]!r}\n")
    except Exception as e:
        out.write(f"  SIMBAD Harvard TAP 10\": ERROR {str(e)[:150]}\n")
    out.flush()
out.close()
