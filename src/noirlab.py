"""NOIRLab Astro Data Lab SQL queries through the REST query manager (2026-12-07).

Root cause of "NOIRLab down": its TAP endpoint returns 502 (server side), and the REST interface answered 401
to us because it needs a token. The public anonymous token the astro-datalab client uses works.
Catalogues include allwise, ls_dr10 (Legacy Surveys), nsc_dr2 (NOIRLab Source Catalog, multi-epoch photometry),
des, smash, sdss, gaia mirrors. A failed query raises NoirlabError: callers record "not done", never "no match".
"""
import hashlib
import io
import time

import pandas as pd
import requests

from tap import CACHE

URL = "https://datalab.noirlab.edu/query/query"
TOKEN = "anonymous.0.0.anon_access"
DIR = CACHE / "noirlab"


class NoirlabError(RuntimeError):
    pass


def query(sql, tries=4, timeout=600, dtype=None):
    """dtype: pass {"col": str} for ids wider than int64 (DESI zpix ids have 30 digits)."""
    DIR.mkdir(parents=True, exist_ok=True)
    f = DIR / (hashlib.sha1(sql.encode()).hexdigest()[:16] + ".csv")
    if f.exists():
        return pd.read_csv(f, dtype=dtype)
    last = None
    for t in range(tries):
        try:
            r = requests.get(URL, params={"sql": sql, "ofmt": "csv", "out": "", "async": "false"},
                             headers={"X-DL-AuthToken": TOKEN, "User-Agent": "dl-client"}, timeout=timeout)
            if r.status_code == 200 and not r.text.startswith("Error"):
                f.write_text(r.text, encoding="utf-8")
                return pd.read_csv(io.StringIO(r.text), dtype=dtype)
            last = f"HTTP {r.status_code}: {' '.join(r.text[:200].split())}"
        except Exception as e:
            last = f"{type(e).__name__}: {str(e)[:200]}"
        time.sleep(30 * (t + 1))
    raise NoirlabError(last)
