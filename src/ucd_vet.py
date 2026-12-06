"""Vet track-D H-alpha events: (1) SIMBAD via Sesame, (2) Gaia G/BP/RP epoch photometry at the SAME transit_id.

A chromospheric flare strong enough to add tens of Angstrom of H-alpha EW should also brighten G/BP
in that transit (flares are blue). An event with flat photometry at that transit is either accretion/
slow emission, or a spectral-extraction artefact; we report both cases and do not guess.
Usage: python src/ucd_vet.py results/ucd_events_z10.csv
"""
import json
import sys

import numpy as np
import pandas as pd

import lightcurves
from known_check import cached_sesame
from tap import RESULTS


def main(path):
    ev = pd.read_csv(path)
    ids = sorted(ev.source_id.unique().tolist())
    try:
        lcs = lightcurves.fetch(ids)
    except Exception as e:
        print("DataLink failed:", str(e)[:150])
        lcs = {}
    rows = []
    for r in ev.itertuples():
        sid = int(r.source_id)
        s = cached_sesame(sid)
        row = {"source_id": sid, "transit_id": int(r.transit_id), "z": round(r.z, 1), "ew": round(r.ew, 1),
               "simbad": s.get("otype"), "simbad_ids": "; ".join(s.get("ids", [])[:4])}
        lc = lcs.get(sid)
        if lc is not None and "transit_id" in lc:
            for band in ("g", "bp", "rp"):
                m = f"{band}_mag"
                if m not in lc:
                    continue
                base = lc[m].median()
                same = lc[lc.transit_id == r.transit_id][m]
                row[f"{band}_base"] = round(float(base), 3)
                row[f"{band}_at_event"] = round(float(same.iloc[0]), 3) if len(same) and np.isfinite(same.iloc[0]) else None
                row[f"{band}_delta"] = (round(row[f"{band}_at_event"] - base, 3) if row[f"{band}_at_event"] is not None else None)
                row[f"{band}_mad"] = round(float(1.4826 * np.nanmedian(np.abs(lc[m] - base))), 3)
        else:
            row["lc"] = "unavailable" if lc is None else "no transit_id column: " + ",".join(lc.columns[:10])
        rows.append(row)
        print(json.dumps(row), flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "ucd_events_vet.csv", index=False)
    print("DONE")


if __name__ == "__main__":
    main(sys.argv[1])
