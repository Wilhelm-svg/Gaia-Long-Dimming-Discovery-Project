"""NEOWISE single exposures for many positions in ONE IRSA TAP query (TAP_UPLOAD join), instead of one
3-5 minute cone query per star (Principle 10; the slowest step of the evidence chain).

Rows are split per source and written to the same cache files wise.neowise() uses (data/cache/
neowise_<source_id>.parquet + .adql), so evidence.py picks them up with no change. Validated against
the per-source cones of Gaia19dpn and Gaia20emj (tests/test_services.py::test_neowise_batch_matches_cone).
Usage: python src/neowise_batch.py   (positions from evidence.load_pool)
"""
import io
import time

import pandas as pd
import requests

from tap import CACHE
from wise import IRSA, NEO_COLS, R

COLS = NEO_COLS  # includes detection ra/dec (trial #40), so wise.nearest can drop blended neighbours
PFX = "neowise2_"


def votable(df):
    rows = "".join(f"<TR><TD>{int(r.source_id)}</TD><TD>{r.ra!r}</TD><TD>{r.dec!r}</TD></TR>" for r in df.itertuples())
    return ('<?xml version="1.0"?><VOTABLE version="1.3" xmlns="http://www.ivoa.net/xml/VOTable/v1.3"><RESOURCE><TABLE>'
            '<FIELD name="sid" datatype="long"/><FIELD name="ra" datatype="double"/><FIELD name="dec" datatype="double"/>'
            f"<DATA><TABLEDATA>{rows}</TABLEDATA></DATA></TABLE></RESOURCE></VOTABLE>")


def fetch(df, timeout=3600):
    adql = (f"SELECT u.sid, {', '.join('n.' + c.strip() for c in COLS.split(','))} FROM neowiser_p1bs_psd AS n, TAP_UPLOAD.up AS u "
            f"WHERE CONTAINS(POINT('ICRS', n.ra, n.dec), CIRCLE('ICRS', u.ra, u.dec, {R})) = 1")
    r = requests.post(f"{IRSA}/async", timeout=120, allow_redirects=False,
                      data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "PHASE": "RUN",
                            "QUERY": adql, "UPLOAD": "up,param:up"},
                      files={"up": ("up.xml", votable(df), "text/xml")})
    if r.status_code not in (200, 303):
        raise RuntimeError(f"IRSA HTTP {r.status_code}: {r.text[:300]}")
    job = r.headers.get("Location") or r.url
    t0 = time.time()
    while time.time() - t0 < timeout:
        phase = requests.get(f"{job}/phase", timeout=60).text.strip()
        if phase == "COMPLETED":
            return pd.read_csv(io.StringIO(requests.get(f"{job}/results/result", timeout=600).text))
        if phase in ("ERROR", "ABORTED"):
            raise RuntimeError(f"IRSA job {phase}: {requests.get(f'{job}/error', timeout=60).text[:500]}")
        time.sleep(10)
    raise TimeoutError(job)


def write_cache(df, res):
    """One cache file per source, identical to what wise.neowise() would have written."""
    n = 0
    for r in df.itertuples():
        f = CACHE / f"{PFX}{int(r.source_id)}.parquet"
        if f.exists():
            continue
        d = res[res.sid == int(r.source_id)].drop(columns="sid")
        if len(d) == 0:
            # A genuine "no NEOWISE detection within 3\"" from a successful batch: record it as a marker
            # (tap.query refuses to cache empty results, which would trigger a slow cone per star).
            (CACHE / f"{PFX}{int(r.source_id)}.empty").write_text("no rows in TAP_UPLOAD batch\n")
            continue
        d.to_parquet(f, index=False)
        (CACHE / f"{PFX}{int(r.source_id)}.adql").write_text(
            f"-- service: {IRSA} (TAP_UPLOAD batch, src/neowise_batch.py)\n-- fetched: {time.strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"SELECT {COLS} FROM neowiser_p1bs_psd WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {R})) = 1\n")
        n += 1
    return n


def main():
    import evidence
    pool = evidence.load_pool()
    todo = pool[[not ((CACHE / f"{PFX}{int(s)}.parquet").exists() or (CACHE / f"{PFX}{int(s)}.empty").exists())
                 for s in pool.source_id]]
    print(f"positions: {len(pool)}, not yet cached: {len(todo)}", flush=True)
    for i in range(0, len(todo), 200):
        chunk = todo.iloc[i:i + 200]
        t0 = time.time()
        res = fetch(chunk)
        print(f"  chunk {i // 200 + 1}: {len(chunk)} positions -> {len(res)} rows, "
              f"{write_cache(chunk, res)} cache files ({time.time() - t0:.0f}s)", flush=True)
    print("DONE")


if __name__ == "__main__":
    main()
