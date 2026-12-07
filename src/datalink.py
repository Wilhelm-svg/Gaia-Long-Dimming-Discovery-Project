"""Gaia DR4 DataLink products by source_id from the ESA archive, cached per (product, source).

Root cause of "DataLink returns an empty body" (2026-12-06/07): we sent DR3-style parameters
(DATA_STRUCTURE=INDIVIDUAL, no RELEASE). DR4 expects RELEASE='Gaia DR4', DATA_STRUCTURE=DATAMODEL_GAIA (one CSV
for all requested sources) or DATAMODEL_STANDARD, LINKING_PARAMETER=SOURCE_ID (ESA 'Datalink products
serialisation', 2026-12-02). With those, Gaia BH1's epoch photometry comes back as a 20 kB CSV, versus ~20 MB
of bulk-CDN row group per star. Products: EPOCH_PHOTOMETRY, EPOCH_PARAMETERS_RVS_SINGLE, EPOCH_ASTROMETRY,
EPOCH_SPECTRUM_XP, MEAN_SPECTRUM_RVS, ... (21 in DR4). Many ids per request are allowed (comma-separated).
A failed request raises DataLinkError: callers record "not done", never "no data".
"""
import gzip
import io
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

from tap import CACHE

URL = "https://gea.esac.esa.int/data-server/data"
DIR = CACHE / "datalink"


class DataLinkError(RuntimeError):
    pass


def _unpack(b):
    if b[:2] == b"PK":
        z = zipfile.ZipFile(io.BytesIO(b))
        parts = []
        for n in z.namelist():
            x = z.read(n)
            parts.append(gzip.decompress(x) if x[:2] == b"\x1f\x8b" else x)
        return parts
    return [gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b]


def _get(chunk, product, tries):
    p = {"RETRIEVAL_TYPE": product, "ID": ",".join(map(str, chunk)), "RELEASE": "Gaia DR4",
         "DATA_STRUCTURE": "DATAMODEL_GAIA", "FORMAT": "csv", "LINKING_PARAMETER": "SOURCE_ID", "VALID_DATA": "false"}
    last = None
    for t in range(tries):
        try:
            r = requests.post(URL, data=p, timeout=900)
            if r.status_code == 200:
                frames = [pd.read_csv(io.BytesIO(x)) for x in _unpack(r.content) if x.strip()]
                d = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=["source_id"])
                res = {}
                for s in chunk:
                    x = d[d.source_id == s].reset_index(drop=True) if len(d) else d
                    x.to_parquet(DIR / f"{product}_{s}.parquet", index=False)
                    res[s] = x
                return res
            last = f"HTTP {r.status_code}: {' '.join(r.text[:200].split())}"
        except Exception as e:
            last = f"{type(e).__name__}: {str(e)[:200]}"
        time.sleep(30 * (t + 1))  # patience: 30, 60, 90 s
    raise DataLinkError(f"{product} for {len(chunk)} ids: {last}")


def fetch(source_ids, product="EPOCH_PHOTOMETRY", tries=4, batch=5, workers=3):
    """{source_id: DataFrame} for the requested ids (cached on disk; empty DataFrame = no rows for that id).
    The server takes ~20 s per source (2026-12-07: 1 id 26 s, 2 ids 45 s), so small batches run on a few
    threads; 3 concurrent requests keep the load on a shared service modest."""
    DIR.mkdir(parents=True, exist_ok=True)
    ids = [int(s) for s in source_ids]
    out, todo = {}, []
    for s in ids:
        f = DIR / f"{product}_{s}.parquet"
        if f.exists():
            out[s] = pd.read_parquet(f)
        else:
            todo.append(s)
    chunks = [todo[k:k + batch] for k in range(0, len(todo), batch)]
    with ThreadPoolExecutor(workers) as ex:
        for res in ex.map(lambda c: _get(c, product, tries), chunks):
            out.update(res)
    return out
