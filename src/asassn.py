"""ASAS-SN Sky Patrol V3 light curves (V 2012-2018, g 2017-now), cached in data/asassn/<source_id>.csv.

Sky Patrol V2 (pyasassn) was retired on 2026-12-01. V3 resolves a Gaia DR4 source_id directly
(/v3/gaia/dr4/<id>/light-curves) and serves light curves as SP3-CSV (# header, then columns
bjd, mag, mag_err, limit, flux, flux_err, quality, detected, camera, band, ...).
clean(): quality == 0, detected, mag_err < 0.15, and per camera+band offsets are left to the caller
(evidence.py subtracts each camera+band median, as it does for ATLAS cameras). Cite Shappee+2014,
Kochanek+2017 and the Sky Patrol V3 paper (release id in each cached file header).
"""
import io
import threading
import time

import pandas as pd
import requests

from tap import DATA

B = "https://asassn-v3.ifa.hawaii.edu"
LC = ("/v3/stars/{id}/lc?aperture=default&band=all&cols=lean&coverage=available&error_model=legacy"
      "&exclude_quality=0&fields=all&rows=all&format=csv")
ADIR = DATA / "asassn"


_LOCK = threading.Lock()  # one request at a time: 4 threads drew HTTP 429 on 2026-12-07


def _get(url, timeout):
    for attempt in range(6):
        with _LOCK:
            r = requests.get(url, timeout=timeout)
            time.sleep(1.0)
        if r.status_code not in (429, 503):
            r.raise_for_status()
            return r
        time.sleep(float(r.headers.get("Retry-After", 20 * (attempt + 1))))
    r.raise_for_status()


def fetch(source_id):
    ADIR.mkdir(parents=True, exist_ok=True)
    f, none = ADIR / f"{int(source_id)}.csv", ADIR / f"{int(source_id)}.none"
    if none.exists():
        return pd.DataFrame()
    if not f.exists():
        r = _get(f"{B}/v3/gaia/dr4/{int(source_id)}/light-curves", 60)
        stars = [s for s in r.json().get("stars", []) if s.get("sep_mas", 1e9) < 1000]
        if not stars:
            none.write_text("no V3 star within 1 arcsec of the Gaia source\n")
            return pd.DataFrame()
        f.write_text(_get(B + LC.format(id=stars[0]["star_id"]), 300).text, encoding="utf-8")
    lines = [l for l in f.read_text(encoding="utf-8").splitlines() if not l.startswith("#")]
    d = pd.read_csv(io.StringIO("\n".join(lines)))
    d["mjd"] = d.bjd - 2400000.5
    return d


def clean(d):
    if len(d) == 0:
        return d
    return d[(d.quality == 0) & (d.detected == 1) & (d.mag_err < 0.15)].copy()
