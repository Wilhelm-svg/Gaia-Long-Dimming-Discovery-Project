"""ATLAS forced photometry for a prioritised subset of the evidence table, 8 tasks at a time
(the server's per-user slot limit), with the same window test and null window as evidence.py.

Priority: not in SIMBAD and no ADS paper, isolated (no Gaia neighbour within 6" less than 1 mag
fainter), then the number of other instruments that already confirm. ATLAS is the one survey that
covers the whole sky every ~2 nights since 2016, so it is the second instrument for the southern,
pre-ZTF part of the pool. Output: results/evidence_atlas.csv. Usage: python src/atlas_batch.py [N]
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd

import evidence
from tap import RESULTS, save_csv


def main(n=150):
    # Tiers from report.py, so DR4 AGN/QSO (tier extragal, trial #38) and crowded fields never take
    # ATLAS slots. Order: A, B, C, then other instruments' confirmations and depth.
    e = pd.read_csv(RESULTS / "candidates.csv", dtype={"source_id": "int64"})
    pool = evidence.load_pool().set_index("source_id")
    e = e[e.tier.isin(["A", "B", "C"])].sort_values(["tier", "n_confirm", "depth"],
                                                     ascending=[True, False, False]).head(n)
    print(f"ATLAS batch: {len(e)} leads", flush=True)
    out, t0 = [], time.time()

    def run(sid):
        r = pool.loc[[sid]].reset_index().iloc[0]
        row, _ = evidence.survey_row(r, "atlas", None, 3, 0.2, atlas=True)
        return {"source_id": sid, "Name": r.Name, **row}

    # as_completed, not map: map yields in submission order, so one slow star hid every finished one
    # (2026-12-07: 3 results had arrived while the log still showed none).
    with ThreadPoolExecutor(8) as ex:
        futs = [ex.submit(run, s) for s in e.source_id]
        for k, fu in enumerate(as_completed(futs)):
            row = fu.result()
            out.append(row)
            print(f"  {k + 1}/{len(e)} {row['Name']} {row.get('atlas')} ({time.time() - t0:.0f}s)", flush=True)
            save_csv(pd.DataFrame(out), RESULTS / "evidence_atlas.csv")
    d = pd.DataFrame(out)
    print(d.atlas.value_counts().to_string())
    nul = d.atlas_null.dropna()
    print(f"null false-confirm {int((nul == 'CONFIRMS').sum())}/{len(nul)}")
    print("DONE")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 150)
