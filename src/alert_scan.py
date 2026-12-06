"""Scan the light curve of EVERY stellar Gaia alert for fading events, whatever the alert comment says.

Why (Principle 7): the census selected alerts by comment words ("fade", "dim", ...) and so missed
Gaia17bpp, alerted as a rise while it was recovering from its 4.5-mag dimming. Here the selection is
the light curve itself: alert_census.event_features + triage on all ~13,000 non-extragalactic alerts.
Alert light curves come from gsaweb (cached in data/alert_lc/), fetched with 4 polite threads.
Output: results/alert_scan.csv (all scanned alerts with features and triage).
Usage: python src/alert_scan.py [max_alerts]
"""
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

import alert_lc
from alert_census import event_features, extragalactic, triage
from tap import DATA, RESULTS


def main(limit=None, cached_only=False):
    a = pd.read_csv(DATA / "gaia_alerts_index.csv")
    a = a[~extragalactic(a.Comment) & ~extragalactic(a.Class)].reset_index(drop=True)
    if cached_only:  # gsaweb unreachable (2026-12-07): scan the light curves already on disk
        a = a[[(alert_lc.ADIR / f"{n}.csv").exists() for n in a.Name]].reset_index(drop=True)
    if limit:
        a = a.head(limit)
    print(f"stellar alerts to scan: {len(a)}", flush=True)
    rng = np.random.default_rng(1)

    def one(name):
        for attempt in range(3):
            try:
                return name, event_features(alert_lc.fetch(name), rng)
            except Exception as e:
                err = str(e)[:80]
                time.sleep(5 * (attempt + 1))
        return name, {"n_g": 0, "lc_err": err}

    rows, t0 = [], time.time()
    with ThreadPoolExecutor(4) as ex:
        for k, (name, f) in enumerate(ex.map(one, a.Name)):
            rows.append({"Name": name, **f})
            if (k + 1) % 500 == 0:
                print(f"  {k + 1}/{len(a)} ({time.time() - t0:.0f}s)", flush=True)
                pd.DataFrame(rows).to_csv(RESULTS / "alert_scan_partial.csv", index=False)
    f = pd.DataFrame(rows)
    d = a[["Name", "Date", "RaDeg", "DecDeg", "AlertMag", "HistoricMag", "Class", "Comment"]].merge(f, on="Name")
    d["triage"] = d.apply(lambda r: triage(r) if r.n_g >= 10 else "NO_LC", axis=1)
    d.to_csv(RESULTS / "alert_scan.csv", index=False)
    print(d.triage.value_counts().to_string())
    print("DONE")


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if x != "--cached"]
    main(int(args[0]) if args else None, cached_only="--cached" in sys.argv)
