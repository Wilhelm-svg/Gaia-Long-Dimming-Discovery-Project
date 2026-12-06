"""Probe SIMBAD, VizieR and Gaia DR4 mirrors with real queries (30-60 s timeouts).
Positive control: HV And (Gaia19cyj), a known VY Scl CV that must be in SIMBAD."""
import io
import time

import pandas as pd
import requests

c = pd.read_csv("results/alert_census.csv", dtype={"source_id": "int64"})
ctrl = c[c.Name == "Gaia19cyj"].iloc[0]
RA, DEC = float(ctrl.ra), float(ctrl.dec)
cone = (f"SELECT TOP 5 main_id, otype, nbref, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {RA}, {DEC}))*3600 AS sep "
        f"FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {RA}, {DEC}, {5/3600})) = 1 ORDER BY sep")


def tap(url, adql, timeout=60):
    t0 = time.time()
    try:
        r = requests.post(f"{url}/sync", timeout=timeout,
                          data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql})
        dt = time.time() - t0
        if r.status_code != 200:
            return f"HTTP {r.status_code} in {dt:.1f}s: {r.text[:150]!r}"
        d = pd.read_csv(io.StringIO(r.text))
        return f"OK {len(d)} rows in {dt:.1f}s: {d.head(3).to_dict('records')}"
    except Exception as e:
        return f"FAIL in {time.time() - t0:.1f}s: {str(e)[:150]}"


print(f"control HV And at {RA:.5f} {DEC:.5f}")
for name, url in [("SIMBAD IDIA", "https://simbad.idia.ac.za/simbad/sim-tap"),
                  ("SIMBAD Harvard", "https://simbad.harvard.edu/simbad/sim-tap"),
                  ("SIMBAD CDS", "https://simbad.cds.unistra.fr/simbad/sim-tap")]:
    print(name, "->", tap(url, cone), flush=True)

viz = f"SELECT TOP 3 * FROM \"B/vsx/vsx\" WHERE 1=CONTAINS(POINT('ICRS', RAJ2000, DEJ2000), CIRCLE('ICRS', {RA}, {DEC}, {10/3600}))"
for name, url in [("VizieR TAP IDIA", "https://tapvizier.idia.ac.za/TAPVizieR/tap"),
                  ("VizieR TAP CDS", "https://tapvizier.cds.unistra.fr/TAPVizieR/tap")]:
    print(name, "->", tap(url, viz), flush=True)
for name, url in [("VizieR asu IDIA", "https://vizier.idia.ac.za/viz-bin/asu-tsv"),
                  ("VizieR asu Harvard", "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv")]:
    t0 = time.time()
    try:
        r = requests.get(url, timeout=60, params={"-source": "B/vsx/vsx", "-c": f"{RA} {DEC}", "-c.rs": 10, "-out": "Name,Type"})
        rows = [l for l in r.text.splitlines() if l and not l.startswith("#")]
        print(name, f"-> HTTP {r.status_code} in {time.time() - t0:.1f}s, last lines: {rows[-2:]}", flush=True)
    except Exception as e:
        print(name, "-> FAIL", str(e)[:150], flush=True)

g = f"SELECT TOP 1 source_id, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE source_id = {int(ctrl.source_id)}"
for name, url in [("Gaia ESA", "https://gea.esac.esa.int/tap-server/tap"),
                  ("Gaia ARI Heidelberg", "https://gaia.ari.uni-heidelberg.de/tap"),
                  ("Gaia AIP", "https://gaia.aip.de/tap")]:
    print(name, "->", tap(url, g), flush=True)
print("DONE")
