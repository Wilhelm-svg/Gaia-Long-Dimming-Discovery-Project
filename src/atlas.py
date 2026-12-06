"""ATLAS forced photometry (fallingstar-data.com), following the official API guide
(https://fallingstar-data.com/forcedphot/apiguide/): submit -> poll -> download -> delete task.

Why: ATLAS covers the whole sky every ~2 nights to ~19.5 mag in c/o since 2015 (southern units in
Chile and South Africa since 2022). It is the only free survey here that reaches dec -45 at G ~ 17-18
across 2015-2026, i.e. it can test our leads' events and look for predicted repeats.

The token is read from the environment (ATLAS_TOKEN) or the git-ignored .env file; never commit it.
Raw results are cached in data/atlas/<source_id>.txt (flux in uJy, so faint states are kept).
"""
import io
import os
import time

import numpy as np
import pandas as pd
import requests

from tap import DATA, ROOT

BASE = "https://fallingstar-data.com/forcedphot"
ADIR = DATA / "atlas"


def token():
    t = os.environ.get("ATLAS_TOKEN")
    env = ROOT / ".env"
    if not t and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("ATLAS_TOKEN="):
                t = line.split("=", 1)[1].strip()
    if not t:
        raise RuntimeError("ATLAS_TOKEN not set (environment or .env)")
    return t


def fetch(source_id, ra, dec, mjd_min=57000.0, poll=15, max_wait=3600):
    """Return the raw ATLAS forced-photometry table for one position (cached)."""
    ADIR.mkdir(parents=True, exist_ok=True)
    f = ADIR / f"{int(source_id)}.txt"
    if not f.exists():
        h = {"Authorization": f"Token {token()}", "Accept": "application/json"}
        task_url = None
        while not task_url:
            r = requests.post(f"{BASE}/queue/", headers=h, timeout=60,
                              data={"ra": ra, "dec": dec, "mjd_min": mjd_min, "send_email": False})
            if r.status_code == 201:
                task_url = r.json()["url"]
            elif r.status_code == 429:  # throttled: wait as told
                time.sleep(int(r.headers.get("Retry-After", 30)))
            else:
                raise RuntimeError(f"ATLAS queue HTTP {r.status_code}: {r.text[:300]}")
        t0 = time.time()
        while True:
            r = requests.get(task_url, headers=h, timeout=60)
            r.raise_for_status()
            j = r.json()
            if j.get("finishtimestamp"):
                if j.get("error_msg"):
                    raise RuntimeError(f"ATLAS task failed: {j['error_msg']}")
                res = requests.get(j["result_url"], headers=h, timeout=120)
                res.raise_for_status()
                f.write_text(res.text, encoding="utf-8")
                requests.delete(task_url, headers=h, timeout=60)
                break
            if time.time() - t0 > max_wait:
                raise TimeoutError(f"ATLAS task not finished after {max_wait} s: {task_url}")
            time.sleep(poll)
    return pd.read_csv(io.StringIO(f.read_text(encoding="utf-8").replace("###", "")), sep=r"\s+")


def clean(d, min_mag5sig=17.5, max_chin=3.0):
    """Standard cuts: no fit error flag, positive flux error, a reasonably deep image, and a PSF fit
    that is not grossly bad. Returns d with a 'night' column (integer MJD)."""
    m = (d["err"] == 0) & (d["duJy"] > 0) & (d["mag5sig"] > min_mag5sig) & (d["chi/N"] < max_chin)
    return d[m].assign(night=np.floor(d.loc[m, "MJD"]).astype(int))


def nightly(d):
    """Inverse-variance weighted flux per night and filter (c, o)."""
    w = 1.0 / d["duJy"] ** 2
    g = d.assign(wf=d["uJy"] * w, w=w).groupby(["F", "night"])
    out = g.agg(mjd=("MJD", "mean"), wf=("wf", "sum"), w=("w", "sum"), n=("uJy", "size")).reset_index()
    out["flux"] = out.wf / out.w
    out["flux_err"] = 1.0 / np.sqrt(out.w)
    return out.drop(columns=["wf", "w"])
