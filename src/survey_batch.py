"""Run one evidence.py survey adapter on the novel tiers (A, B, C from results/candidates.csv), with
the same window test and null window. For surveys added after the main evidence run (ASAS-SN, trial #39)
so the whole pool need not be re-run. Output: results/evidence_<survey>.csv (report.py merges it).
Usage: python src/survey_batch.py <survey> [N]
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd

import evidence
from tap import RESULTS, save_csv


def main(survey, n=400):
    fn, applies, mf, fl = evidence.SURVEYS[survey]
    e = pd.read_csv(RESULTS / "candidates.csv", dtype={"source_id": "int64"})
    pool = evidence.load_pool().drop_duplicates("source_id").set_index("source_id")
    e = e[e.tier.isin(["A", "B", "C"]) & e.source_id.isin(pool.index)].sort_values(
        ["tier", "n_confirm", "depth"], ascending=[True, False, False]).head(n)
    rows = [pool.loc[[s]].reset_index().iloc[0] for s in e.source_id]
    rows = [r for r in rows if applies(r)]
    print(f"{survey}: {len(rows)} leads", flush=True)
    out, t0 = [], time.time()

    def run(r):
        row, _ = evidence.survey_row(r, survey, fn, mf, fl)
        return {"source_id": r.source_id, "Name": r.Name, **row}

    with ThreadPoolExecutor(4) as ex:  # as_completed: one slow star must not hide finished ones
        for k, fu in enumerate(as_completed([ex.submit(run, r) for r in rows])):
            row = fu.result()
            out.append(row)
            if (k + 1) % 10 == 0 or row.get(survey) == "CONFIRMS":
                print(f"  {k + 1}/{len(rows)} {row['Name']} {row.get(survey)} ({time.time() - t0:.0f}s)", flush=True)
            if (k + 1) % 10 == 0:
                save_csv(pd.DataFrame(out), RESULTS / f"evidence_{survey}.csv")
    d = pd.DataFrame(out)
    save_csv(d, RESULTS / f"evidence_{survey}.csv")
    print(d[survey].value_counts().to_string())
    nul = d[f"{survey}_null"].dropna()
    print(f"null false-confirm {int((nul == 'CONFIRMS').sum())}/{len(nul)}")
    print("DONE")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 400)
