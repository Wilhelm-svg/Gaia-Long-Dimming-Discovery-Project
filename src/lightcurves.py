"""Fetch DR4 epoch photometry via DataLink (anonymous: max 50 sources per call) and plot.

Light curves are cached per source in data/lc/<source_id>.parquet (G, BP, RP rows).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

LC = Path(__file__).resolve().parent.parent / "data" / "lc"


DATA_SERVER = "https://gea.esac.esa.int/data-server/data"


def _download(ids, retries=2, timeout=300):
    """POST to the DataLink data server; returns a list of DataFrames (zip of CSVs or CSV).
    2026-12-06: 3 ids took ~2 min and a 25-id request exceeded 90 s, so the timeout is 300 s."""
    import io
    import time
    import zipfile

    import requests
    params = {"RETRIEVAL_TYPE": "EPOCH_PHOTOMETRY", "RELEASE": "Gaia DR4", "FORMAT": "csv",
              "DATA_STRUCTURE": "DATAMODEL_GAIA", "ID": ",".join(str(i) for i in ids)}
    last = None
    for attempt in range(retries):
        try:
            r = requests.post(DATA_SERVER, data=params, timeout=timeout)
            r.raise_for_status()
            buf = r.content
            if buf[:2] == b"PK":
                with zipfile.ZipFile(io.BytesIO(buf)) as z:
                    return [pd.read_csv(z.open(n), comment="#") for n in z.namelist() if n.endswith(".csv")]
            if buf[:2] == b"\x1f\x8b":
                import gzip
                buf = gzip.decompress(buf)
            return [pd.read_csv(io.BytesIO(buf), comment="#")]
        except Exception as e:
            last = e
            time.sleep(15 * (attempt + 1))
    raise RuntimeError(f"DataLink failed for {len(ids)} ids: {last}")


def fetch(source_ids, chunk=10):
    """Cache-first download. A failed chunk is reported and skipped so one slow request does not
    abort a batch; callers must handle sources missing from the returned dict."""
    LC.mkdir(parents=True, exist_ok=True)
    todo = [int(s) for s in source_ids if not (LC / f"{int(s)}.parquet").exists()]
    if todo:  # bulk CDN first (identical files; DataLink returned 503 for hours on 2026-12-07)
        try:
            import gaia_bulk
            gaia_bulk.fetch(todo)
        except Exception as e:
            print(f"  bulk route failed ({str(e)[:100]}); falling back to DataLink", flush=True)
        todo = [s for s in todo if not (LC / f"{s}.parquet").exists()]
    for i in range(0, len(todo), chunk):
        try:
            parts = _download(todo[i:i + chunk])
        except RuntimeError as e:
            print(f"  DataLink chunk {i // chunk + 1}: skipped ({str(e)[:100]})", flush=True)
            continue
        for df in parts:
            if "source_id" not in df:
                continue
            for sid, g in df.groupby("source_id"):
                g.to_parquet(LC / f"{int(sid)}.parquet", index=False)
        print(f"  DataLink {min(i + chunk, len(todo))}/{len(todo)}", flush=True)
    return {int(s): pd.read_parquet(LC / f"{int(s)}.parquet")
            for s in source_ids if (LC / f"{int(s)}.parquet").exists()}


def plot(sid, df, title, out):
    fig, ax = plt.subplots(figsize=(9, 3.2))
    tcols = [c for c in df.columns if c.endswith("obs_time")]
    for band, colr in (("g", "k"), ("bp", "b"), ("rp", "r")):
        t, m = f"{band}_obs_time", f"{band}_mag"
        if t in df and m in df:
            x, y = np.asarray(df[t], float), np.asarray(df[m], float)
            ok = np.isfinite(x) & np.isfinite(y)
            ax.plot(x[ok], y[ok], ".", ms=3, color=colr, label=band.upper())
    if not tcols:
        ax.text(0.1, 0.5, "columns: " + ", ".join(df.columns[:12]), transform=ax.transAxes, fontsize=6)
    ax.invert_yaxis()
    ax.set_xlabel("BJD - 2455197.5 (TCB)")
    ax.set_ylabel("mag")
    ax.set_title(title, fontsize=8)
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out, dpi=110)
    plt.close(fig)
