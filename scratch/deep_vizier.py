"""Per-catalogue VizieR cones (Harvard mirror, asu-tsv) for the three leads, 10" unless noted.
Raw responses saved to data/cache/vizier_deep/<lead>_<cat>.tsv; summary in scratch/deep_vizier.txt.
A catalogue that errors is reported as UNCHECKED, never as 'not found'."""
import time
from pathlib import Path
import requests

URL = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
LEADS = {"Gaia19dpn": (216.992252, -44.891537), "Gaia19bis": (261.180478, -45.750697),
         "Gaia17akq": (260.52216, -42.45834)}
CATS = [
    ("B/vsx/vsx", "VSX"), ("II/366/catalog", "ASAS-SN variables (Christy+2023)"),
    ("J/AJ/156/241/table4", "ATLAS variables (Heinze+2018)"), ("I/358/vclassre", "Gaia DR3 vari_classifier_result"),
    ("I/358/vst", "Gaia DR3 vari_summary"), ("J/ApJS/254/33/table1", "SPICY (Kuhn+2021)"),
    ("J/A+A/674/A21/table1", "Gaia DR3 YSO candidates (Marton+2023) [cat id UNVERIFIED]"),
    ("J/MNRAS/487/2522/table", "Gaia DR2+WISE YSO candidates (Marton+2019) [cat id UNVERIFIED]"),
    ("J/MNRAS/458/3479/models", "AllWISE YSO candidates (Marton+2016) [cat id UNVERIFIED]"),
    ("J/A+A/620/A172/pms", "Zari+2018 Gaia DR2 PMS within 500 pc"),
    ("J/A+A/623/A112/table1", "Damiani+2019 Sco-Cen PMS [cat id UNVERIFIED]"),
    ("J/A+A/677/A59/table1", "Ratzenbock+2023 Sco-Cen SigMA [cat id UNVERIFIED]"),
    ("J/ApJ/917/23/table1", "Kerr+2021 SPYGLASS young stars [cat id UNVERIFIED]"),
    ("J/AJ/158/122/table1", "Kounkel & Covey 2019 strings [cat id UNVERIFIED]"),
    ("J/A+A/673/A114/members", "Hunt & Reffert 2023 cluster members"),
    ("J/ApJS/258/16/tess-ebs", "TESS EBs (Prsa+2022) [cat id UNVERIFIED]"),
    ("IV/39/tic82", "TESS Input Catalog v8.2"), ("II/246/out", "2MASS PSC"),
    ("II/328/allwise", "AllWISE"), ("II/365/catwise", "CatWISE2020"),
    ("J/A+A/682/A34/erass1-m", "eRASS1 main [cat id UNVERIFIED]"), ("II/335/galex_ais", "GALEX AIS"),
    ("I/355/gaiadr3", "Gaia DR3 (for 2MASS/DR3 names)"),
]
OUT = Path("data/cache/vizier_deep")
OUT.mkdir(parents=True, exist_ok=True)
log = open("scratch/deep_vizier.txt", "w", encoding="utf-8")
for lead, (ra, dec) in LEADS.items():
    log.write(f"\n===== {lead} {ra} {dec}\n")
    for cat, label in CATS:
        params = {"-source": cat, "-c": f"{ra} {dec}", "-c.rs": "10", "-out.max": "50",
                  "-out.add": "_r", "-sort": "_r", "-out.all": ""}
        status = "UNCHECKED"
        for attempt in range(2):
            try:
                r = requests.get(URL, params=params, timeout=90)
                txt = r.text
                (OUT / f"{lead}_{cat.replace('/', '_')}.tsv").write_text(txt, encoding="utf-8")
                if r.status_code != 200:
                    status = f"UNCHECKED (HTTP {r.status_code})"
                    continue
                if "#INFO\tQUERY_STATUS=ERROR" in txt or "Unknown catalogue" in txt or "No catalogue" in txt:
                    err = [l for l in txt.splitlines() if "ERROR" in l or "nknown" in l][:2]
                    status = f"UNCHECKED (catalogue error: {err})"
                    break
                rows = [l for l in txt.splitlines() if l and not l.startswith("#")]
                # asu-tsv: header line, units line, dashes line, then data
                data = rows[3:] if len(rows) >= 3 else []
                status = f"{len(data)} rows within 10\""
                if data:
                    status += "\n      HEADER: " + rows[0][:400] + "\n      " + "\n      ".join(d[:400] for d in data[:3])
                break
            except Exception as e:
                status = f"UNCHECKED ({str(e)[:120]})"
                time.sleep(3)
        log.write(f"  {cat:28s} {label}: {status}\n")
        log.flush()
        time.sleep(0.5)
log.close()
