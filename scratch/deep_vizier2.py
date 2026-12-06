"""Second VizieR pass at catalogue level (all tables), because several table names in deep_vizier.py
were wrong and VizieR reports that as '#INFO Error=Table ... does not exist' with zero rows.
Logs the catalogue title (to verify which catalogue was searched), per-table row counts and any errors.
Raw responses: data/cache/vizier_deep/cat_<lead>_<cat>.tsv; summary: scratch/deep_vizier2.txt"""
import time
from pathlib import Path
import requests

URL = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
LEADS = {"Gaia19dpn": (216.992252, -44.891537), "Gaia19bis": (261.180478, -45.750697),
         "Gaia17akq": (260.52216, -42.45834)}
CATS = ["II/366", "J/AJ/156/241", "I/358", "J/ApJS/254/33", "J/A+A/674/A21", "J/MNRAS/487/2522",
        "J/MNRAS/458/3479", "J/A+A/620/A172", "J/A+A/623/A112", "J/A+A/677/A59", "J/ApJ/917/23",
        "J/AJ/158/122", "J/A+A/673/A114", "J/ApJS/258/16", "II/365", "J/A+A/682/A34", "J/A+A/661/A1",
        "J/AJ/167/196", "J/A+A/688/A1"]
OUT = Path("data/cache/vizier_deep")
OUT.mkdir(parents=True, exist_ok=True)
log = open("scratch/deep_vizier2.txt", "w", encoding="utf-8")
for lead, (ra, dec) in LEADS.items():
    log.write(f"\n===== {lead} {ra} {dec}\n")
    for cat in CATS:
        params = {"-source": cat, "-c": f"{ra} {dec}", "-c.rs": "10", "-out.max": "50", "-out.add": "_r"}
        try:
            r = requests.get(URL, params=params, timeout=120)
            txt = r.text
            (OUT / f"cat_{lead}_{cat.replace('/', '_')}.tsv").write_text(txt, encoding="utf-8")
            lines = txt.splitlines()
            title = next((l[8:].strip() for l in lines if l.startswith("#Title:")), "?")
            errs = [l.strip() for l in lines if "Error=" in l]
            # split per table: '#Table' markers; data rows are non-comment lines after the '---' separator
            tables, cur, seen_dash = {}, None, False
            for l in lines:
                if l.startswith("#Name:") and "/" in l and l.count("/") > cat.count("/"):
                    cur, seen_dash = l[6:].strip(), False
                    tables[cur] = []
                elif cur and l.startswith("-"):
                    seen_dash = True
                elif cur and seen_dash and l and not l.startswith("#"):
                    tables[cur].append(l)
            hits = {k: v for k, v in tables.items() if v}
            status = (f"HTTP {r.status_code}; title: {title[:90]}; tables searched {len(tables)}; "
                      f"tables with rows: {len(hits)}" + (f"; ERRORS: {errs[:2]}" if errs else ""))
            log.write(f"  {cat:18s} {status}\n")
            for k, v in hits.items():
                log.write(f"      {k}: {len(v)} rows; first: {v[0][:300]}\n")
        except Exception as e:
            log.write(f"  {cat:18s} UNCHECKED ({str(e)[:150]})\n")
        log.flush()
        time.sleep(0.5)
log.close()
