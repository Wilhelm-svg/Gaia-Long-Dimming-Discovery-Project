"""Gaia Science Alerts G-band light curves (gsaweb), cached in data/alert_lc/<Name>.csv.

Why: DR4 DataLink served ~10 light curves per 10 minutes on 2026-12-06, while the alert pages give
per-transit G for 2014 to the end of Gaia observations (2025), a longer baseline than DR4. They have
no BP/RP, so the colour test still needs DR4 epoch photometry (lightcurves.py) for the shortlist.
Rows marked 'untrusted' or 'null' by the alert pipeline are dropped.
Output columns match the DR4 epoch format used by alert_census.event_features: g_obs_time
(BJD(TCB) - 2455197.5) and g_mag.
"""
import io
import time

import pandas as pd
import requests

from tap import DATA

URL = "https://gsaweb.ast.cam.ac.uk/alerts/alert/{name}/lightcurve.csv"
ADIR = DATA / "alert_lc"
GAIA_T0 = 2455197.5


OFFLINE = False  # True: cache only, never contact gsaweb (it timed out on 2026-12-07)


def fetch(name):
    ADIR.mkdir(parents=True, exist_ok=True)
    f = ADIR / f"{name}.csv"
    if not f.exists() and OFFLINE:
        raise FileNotFoundError(f"{name}: not cached and alert_lc.OFFLINE is set")
    if not f.exists():
        r = requests.get(URL.format(name=name), timeout=60)
        r.raise_for_status()
        f.write_text(r.text, encoding="utf-8")
        time.sleep(0.3)  # be polite to the alerts server
    lines = [l for l in f.read_text(encoding="utf-8").splitlines() if "," in l]
    if not lines:
        return pd.DataFrame(columns=["g_obs_time", "g_mag"])
    lines[0] = lines[0].lstrip("#")
    d = pd.read_csv(io.StringIO("\n".join(lines)))
    d["g_mag"] = pd.to_numeric(d["averagemag"], errors="coerce")
    d["g_obs_time"] = d["JD(TCB)"] - GAIA_T0
    return d.dropna(subset=["g_mag"])[["g_obs_time", "g_mag"]].reset_index(drop=True)
