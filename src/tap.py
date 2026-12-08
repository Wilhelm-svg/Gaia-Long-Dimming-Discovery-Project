"""Minimal TAP client with caching and provenance.

Each query result is cached as parquet in data/cache/<name>.parquet and the ADQL
text is stored alongside it (<name>.adql), so every result can be reproduced.
"""
import hashlib
import io
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
DATA, RESULTS = ROOT / "data", ROOT / "results"
CACHE = DATA / "cache"
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap"
# Gaia DR4 is also served by the ARI Heidelberg partner data centre (verified 2026-12-07: gaiadr4.gaia_source
# answered in 3 s while ESA returned 503). Gaia queries fail over to it; cached results record the service used.
GAIA_MIRRORS = [GAIA_TAP, "https://gaia.ari.uni-heidelberg.de/tap"]
_GOOD_FILE = CACHE / "_tap_last_good.txt"  # failover memory shared by all processes (each job used to
# start at ESA and wait out a 503 first)


def _load_good():
    try:
        svc, ts = _GOOD_FILE.read_text().split()
        if svc in GAIA_MIRRORS and time.time() - float(ts) < 1800:  # trust it for 30 min, then retry ESA
            return svc
    except Exception:
        pass
    return GAIA_TAP


_last_good = {"gaia": _load_good()}  # failover memory: skip a server that just returned 503
SIMBAD_TAP = "https://simbad.cds.unistra.fr/simbad/sim-tap"
VIZIER_TAP = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap"


def save_csv(df, path):
    """Atomic CSV write (temp file + os.replace), so readers such as `git add` or report.py never see a
    half-written file while a batch job is updating it (git 'short read' error, 2026-12-07)."""
    import os
    tmp = Path(str(path) + ".tmp")
    df.to_csv(tmp, index=False)
    os.replace(tmp, path)


class QueryError(ValueError):
    """The service rejected the query itself (HTTP 400): retrying will not help."""


def _post_sync(service, adql, timeout):
    r = requests.post(f"{service}/sync", timeout=timeout,
                      data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql})
    if r.status_code == 400:
        raise QueryError(r.text[-1500:])
    r.raise_for_status()
    return r.text


def _run_async(service, adql, timeout):
    r = requests.post(f"{service}/async", timeout=60, allow_redirects=False,
                      data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                            "PHASE": "RUN", "QUERY": adql})
    if r.status_code not in (200, 303):
        r.raise_for_status()
    job = r.headers.get("Location") or r.url
    t0 = time.time()
    while time.time() - t0 < timeout:
        phase = requests.get(f"{job}/phase", timeout=60).text.strip()
        if phase == "COMPLETED":
            res = requests.get(f"{job}/results/result", timeout=timeout)
            res.raise_for_status()
            return res.text
        if phase in ("ERROR", "ABORTED"):
            err = requests.get(f"{job}/error", timeout=60).text
            raise RuntimeError(f"TAP job {phase}: {err[-1500:]}")
        time.sleep(5)
    raise TimeoutError(f"TAP job not finished after {timeout}s: {job}")


def query(adql, name=None, service=GAIA_TAP, mode="sync", retries=4, timeout=180, refresh=False):
    """Run an ADQL query and return a DataFrame, using the on-disk cache when present."""
    name = name or hashlib.sha1((service + adql).encode()).hexdigest()[:16]
    CACHE.mkdir(parents=True, exist_ok=True)
    pq, txt = CACHE / f"{name}.parquet", CACHE / f"{name}.adql"
    if pq.exists() and not refresh:
        # The cache is keyed by name, so a caller reusing a name for a different query silently got the old
        # rows (2026-12-08: cc_dark_vet's "cc56_phot" returned the 17 stars of #56 for the 184 of #64f). Serve
        # the cache only if the stored ADQL is the same query.
        old = txt.read_text().split("\n", 2)[-1].strip() if txt.exists() else None
        if old is None or old == adql.strip():
            return pd.read_parquet(pq)
        print(f"WARNING: cache {name} holds a different query; refetching", flush=True)
    last = None
    services = list(GAIA_MIRRORS) if service == GAIA_TAP else [service]
    if service == GAIA_TAP and _last_good["gaia"] in services:  # start with the mirror that last worked
        services.remove(_last_good["gaia"])
        services.insert(0, _last_good["gaia"])
    for attempt in range(retries):
        svc = services[attempt % len(services)]  # alternate ESA and the mirror on failures
        try:
            text = (_post_sync if mode == "sync" else _run_async)(svc, adql, timeout)
            df = pd.read_csv(io.StringIO(text))
            if df.empty:  # never cache an empty result; it is usually a query mistake
                print(f"WARNING: query {name} returned 0 rows (not cached)")
                return df
            # archive row caps seen here: sync TOP default, anonymous async, ARI sync (100000, 2026-12-07)
            if len(df) in (2000, 50000, 100000):
                raise QueryError(f"query {name} returned exactly {len(df)} rows: likely truncated by a "
                                   f"service row limit; split the query")
            df.to_parquet(pq, index=False)
            txt.write_text(f"-- service: {svc}\n-- fetched: {time.strftime('%Y-%m-%d %H:%M:%S')}\n{adql}\n")
            if service == GAIA_TAP:
                _last_good["gaia"] = svc
                try:
                    _GOOD_FILE.write_text(f"{svc} {time.time()}")
                except OSError:
                    pass
            return df
        except QueryError as e:
            if svc == service:  # the primary rejected the query itself: retrying will not help
                raise
            last = e  # a mirror may lack a table or column the primary has: fall back to the primary
        except Exception as e:  # archive returns 503 under load; back off and retry
            last = e
            print(f"  retry {attempt + 1}/{retries} for {name}: {str(e)[:120]}", flush=True)
            # a mirror is waiting: switch at once; back off only after every server has failed
            if (attempt + 1) % len(services):
                continue
            time.sleep(min(15 * (attempt + 1), 60))
    raise RuntimeError(f"query {name} failed after {retries} tries: {last}")
