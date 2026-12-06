"""SIMBAD (IDIA mirror) 10" cones for the leads, with positive controls, plus linked references."""
import sys
import pandas as pd
sys.path.insert(0, "src")
from novelty import simbad_cone, simbad_refs, to_j2000

c = pd.read_csv("results/alert_census.csv", dtype={"source_id": "int64"})
names = {"Gaia19dpn": "lead", "Gaia19bis": "lead", "Gaia17akq": "lead",
         "Gaia19cyj": "control (HV And, VY Scl CV)", "Gaia19cbi": "control (V487 Vel, DY Per)",
         "Gaia19epi": "control (IGR J17329-2731)", "Gaia19aow": "control (in Tzanidakis+2025)"}
for n, role in names.items():
    r = c[c.Name == n].iloc[0]
    print(f"===== {n} [{role}] Gaia DR4 {r.source_id}  RA {r.ra:.5f} Dec {r.dec:.5f}", flush=True)
    try:
        rows = simbad_cone(r.ra, r.dec, 10.0)
    except Exception as e:
        print("  ERROR", str(e)[:200]); continue
    if not rows:
        print("  no SIMBAD object within 10\"")
    for o in rows:
        print(f"  {o['sep']:.2f}\"  {o['main_id']}  otype={o['otype']}  nbref={o['nbref']}")
        print(f"     ids: {(o.get('ids') or '')[:300]}")
        if o["sep"] < 2 and o["nbref"]:
            try:
                for ref in simbad_refs(o["oid"]):
                    print(f"     ref {ref['year']} {ref['bibcode']} {str(ref.get('title') or '')[:110]}")
            except Exception as e:
                print("     refs ERROR:", str(e)[:400])
print("DONE")
