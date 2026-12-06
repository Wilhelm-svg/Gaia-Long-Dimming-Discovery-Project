"""Environment of the three leads: clusters (Hunt & Reffert 2023) within 1 deg, WISE HII regions
(Anderson+2014) and dark clouds (Dobashi+2005, Lynds) within 30', plus the Marton+2019 Gaia DR2 x AllWISE
YSO probabilities (now VizieR II/360) within 10". Harvard VizieR mirror. Output: scratch/deep_env.txt"""
import time
import requests

URL = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
LEADS = {"Gaia19dpn": (216.992252, -44.891537), "Gaia19bis": (261.180478, -45.750697),
         "Gaia17akq": (260.52216, -42.45834)}
QS = [("J/A+A/673/A114/clusters", 3600, "Hunt & Reffert 2023 clusters"),
      ("J/ApJS/212/1/wise_hii", 1800, "Anderson+2014 WISE HII regions"),
      ("J/PASJ/57/S1/table3", 1800, "Dobashi+2005 dark clouds"),
      ("VII/7A/ldn", 1800, "Lynds dark nebulae"),
      ("II/360", 10, "Marton+2019 Gaia DR2 x AllWISE YSO"),
      ("J/A+A/677/A59", 3600, "Ratzenbock+2023 Sco-Cen SigMA members within 1 deg")]
log = open("scratch/deep_env.txt", "w", encoding="utf-8")
for lead, (ra, dec) in LEADS.items():
    log.write(f"\n===== {lead}\n")
    for cat, rad, lab in QS:
        try:
            r = requests.get(URL, timeout=120, params={"-source": cat, "-c": f"{ra} {dec}", "-c.rs": str(rad),
                                                       "-out.max": "15", "-out.add": "_r", "-sort": "_r"})
            lines = r.text.splitlines()
            errs = [l for l in lines if "Error=" in l]
            hdr = None
            data, dash = [], False
            for l in lines:
                if l.startswith("_r") or (not l.startswith("#") and hdr is None and "\t" in l and not dash and l.strip()):
                    hdr = hdr or l
                if l.startswith("-") and hdr:
                    dash = True
                    continue
                if dash and l and not l.startswith("#"):
                    data.append(l)
                if l.startswith("#Table") or l.startswith("#RESOURCE"):
                    dash = False
            log.write(f"  {lab} ({cat}, r={rad}\"): {len(data)} rows" + (f" ERR {errs}" if errs else "") + "\n")
            if hdr and data:
                log.write("    " + hdr[:300] + "\n")
                for d_ in data[:6]:
                    log.write("    " + d_[:300] + "\n")
        except Exception as e:
            log.write(f"  {lab}: UNCHECKED {str(e)[:120]}\n")
        log.flush()
        time.sleep(0.5)
log.close()
