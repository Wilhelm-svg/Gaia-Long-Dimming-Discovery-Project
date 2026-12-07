"""Literature novelty check through the NASA ADS API (token ADS_TOKEN in .env, never logged): for each
candidate, count papers whose full text or abstract mentions its Gaia source_id (any release) or its name.
SIMBAD lags the literature (#51c: 3 WR stars were in the WR catalogue but not SIMBAD), and DR4 is days old,
so a paper may already describe an object SIMBAD does not list.
Positive control: Gaia BH2 (5870569352746779008) must return papers.
Input: results/novelty_targets.csv (source_id, name, channel). Output: results/ads_check.csv.
Usage: python src/ads_check.py"""
import time

import pandas as pd
import requests

from tap import RESULTS, save_csv

URL = "https://api.adsabs.harvard.edu/v1/search/query"


def token():
    for line in open(".env", encoding="utf-8"):
        if line.startswith("ADS_TOKEN="):
            return line.split("=", 1)[1].strip().strip('"')
    raise RuntimeError("ADS_TOKEN missing from .env")


def search(q, tok):
    for k in range(4):
        r = requests.get(URL, params={"q": q, "fl": "bibcode,title,year", "rows": 5, "sort": "date desc"},
                         headers={"Authorization": f"Bearer {tok}"}, timeout=90)
        if r.status_code == 200:
            d = r.json()["response"]
            return d["numFound"], "; ".join(f"{x['bibcode']} {x.get('title', [''])[0][:70]}" for x in d["docs"])
        if r.status_code == 429:  # rate limit: 5,000 queries/day, short bursts throttled
            time.sleep(30 * (k + 1))
            continue
        time.sleep(10)
        last = f"HTTP {r.status_code}"
    raise RuntimeError(last)


def main():
    tok = token()
    t = pd.read_csv(RESULTS / "novelty_targets.csv", dtype={"source_id": "int64"})
    t = pd.concat([pd.DataFrame([{"source_id": 5870569352746779008, "name": "Gaia BH2", "channel": "control"}]), t])
    rows = []
    for r in t.itertuples():
        q = f'full:"{r.source_id}"'
        if isinstance(r.name, str) and r.name.strip():
            q += f' OR abs:"{r.name.strip()}"'
        try:
            n, top = search(q, tok)
        except RuntimeError as e:
            n, top = -1, f"ERROR {e}"
        rows.append({"source_id": r.source_id, "name": r.name, "channel": r.channel, "ads_n": n, "ads_top": top})
        print(rows[-1]["channel"], r.source_id, r.name, n, top[:150], flush=True)
        time.sleep(1)
    d = pd.DataFrame(rows)
    save_csv(d, RESULTS / "ads_check.csv")
    ctrl = d[d.channel == "control"].ads_n.iloc[0]
    print(f"control Gaia BH2: {ctrl} papers ({'OK' if ctrl > 0 else 'CHECK FAILED: results void'})")
    print(d.groupby("channel").ads_n.agg(lambda x: f"{(x == 0).sum()} with 0 papers / {len(x)}").to_string())
    print("DONE")


if __name__ == "__main__":
    main()
