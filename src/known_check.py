"""Batch SIMBAD check via Sesame for candidate lists (works while SIMBAD TAP is down).

Uses dr3_source_id when the candidate file has it, else the DR4 source_id (most DR4 ids equal
the DR3 id of the same source; a miss on a changed id is reported as 'sesame: not found', never
as 'new'). Cache: data/cache/sesame/<id>.json. Output: <file>_sesame.csv + a summary line.
Usage: python src/known_check.py results/a_candidates.csv [more.csv ...]
"""
import json
import sys
import time
from pathlib import Path

import pandas as pd

from novelty import sesame
from tap import CACHE

SDIR = CACHE / "sesame"


def cached_sesame(i):
    SDIR.mkdir(parents=True, exist_ok=True)
    f = SDIR / f"{i}.json"
    if f.exists():
        return json.loads(f.read_text())
    for attempt in range(2):
        try:
            out = sesame(i)
            f.write_text(json.dumps(out))
            time.sleep(1.0)
            return out
        except Exception as e:
            err = str(e)[:80]
            time.sleep(5)
    return {"error": err}


_DR3 = None


def dr3_id(source_id):
    """Exact DR3 id for a DR4 source from the cached dr3_neighbourhood queries (int64 parquet).
    Never read dr3_source_id from CSV: float round-trips corrupted 41/54 ids (audit 2026-12-06).
    Falls back to the DR4 id, which equals the DR3 id for 97.7% of cached matches."""
    global _DR3
    if _DR3 is None:
        fs = sorted(CACHE.glob("dr3nb_*.parquet"))
        _DR3 = (pd.concat([pd.read_parquet(f) for f in fs]).drop_duplicates("source_id")
                .set_index("source_id")["dr3_source_id"].to_dict() if fs else {})
    return int(_DR3.get(int(source_id), int(source_id)))


def run(path):
    df = pd.read_csv(path, dtype={"source_id": "int64"})
    rows = []
    for sid in df["source_id"]:
        o = cached_sesame(dr3_id(sid))
        rows.append({"source_id": sid, "simbad_otype": o.get("otype"), "simbad_nbref": o.get("nbref"),
                     "simbad_ids": "; ".join(o.get("ids", [])[:6]), "sesame_err": o.get("error")})
    out = df[["source_id"]].merge(pd.DataFrame(rows), on="source_id")
    out.to_csv(Path(path).with_name(Path(path).stem + "_sesame.csv"), index=False)
    found = out.simbad_otype.notna().sum()
    err = out.sesame_err.notna().sum()
    print(f"{path}: {len(out)} rows, in SIMBAD {found}, errors {err}")
    print(out[out.simbad_otype.notna()].simbad_otype.value_counts().head(12).to_string())


if __name__ == "__main__":
    for p in sys.argv[1:]:
        run(p)
    print("DONE")
