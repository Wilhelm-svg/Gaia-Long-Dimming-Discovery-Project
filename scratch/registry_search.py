"""Use the IVO registry (RegTAP at GAVO, reg.g-vo.org) to discover which services and VizieR catalogues hold
what we need, instead of guessing catalogue ids. Two questions:
 1. VizieR catalogue ids for: hot subdwarfs, R CrB stars, Wolf-Rayet, BLAPs, LAMOST/APOGEE radial velocities,
    spectroscopic binaries (novelty and independent checks of #44/#48/#49 candidates).
 2. Which TAP services anywhere publish Gaia DR4 (mirrors beyond ESA and ARI)."""
import requests
import pandas as pd

REG = "https://dc.g-vo.org/tap/sync"  # reg.g-vo.org fails TLS verification; the rr schema lives on GAVO DC


def q(adql):
    r = requests.post(REG, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, timeout=120)
    r.raise_for_status()
    from io import StringIO
    return pd.read_csv(StringIO(r.text))


pd.set_option("display.width", 250, "display.max_colwidth", 110, "display.max_rows", 200)
for kw in ["%hot subdwarf%", "%subdwarf B%", "%hot subluminous%", "%R Coronae Borealis%", "%RCB %", "%Wolf-Rayet%",
           "%blue large-amplitude%", "%BLAP%", "%LAMOST%radial velocit%", "%APOGEE%", "%spectroscopic binar%",
           "%white dwarf%main-sequence%binar%"]:
    try:
        d = q(f"SELECT ivoid, res_title FROM rr.resource WHERE ivoid LIKE 'ivo://cds.vizier/%' "
              f"AND 1=ivo_nocasematch(res_title, '{kw}')")
        print(f"\n== {kw}: {len(d)}")
        print(d.head(25).to_string(index=False))
    except Exception as e:
        print(f"\n== {kw}: ERROR {str(e)[:150]}")
try:
    d = q("SELECT r.ivoid, r.res_title, i.access_url FROM rr.resource AS r NATURAL JOIN rr.interface AS i "
          "WHERE 1=ivo_nocasematch(r.res_title, '%Gaia%DR4%') AND i.intf_type='vs:paramhttp'")
    print(f"\n== services with 'Gaia DR4' in the title: {len(d)}")
    print(d.head(40).to_string(index=False))
except Exception as e:
    print("Gaia DR4 services: ERROR", str(e)[:200])
try:
    d = q("SELECT DISTINCT r.ivoid, i.access_url FROM rr.resource AS r NATURAL JOIN rr.capability AS c NATURAL JOIN "
          "rr.interface AS i WHERE c.standard_id LIKE 'ivo://ivoa.net/std/tap%' AND "
          "(1=ivo_nocasematch(r.res_description, '%gaiadr4%') OR 1=ivo_nocasematch(r.res_description, '%Gaia DR4%'))")
    print(f"\n== TAP services mentioning Gaia DR4 in their description: {len(d)}")
    print(d.head(40).to_string(index=False))
except Exception as e:
    print("TAP Gaia DR4: ERROR", str(e)[:200])
print("DONE")
