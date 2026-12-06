"""Fetch public TNS object pages for the six alerts and report whether any classification report,
spectrum, or non-Gaia AT report exists. Usage: python -u scratch/tns_six.py > scratch/tns_six_out.txt"""
import re
import time
import urllib.request

UA = {"User-Agent": 'tns_marker{"tns_id":0,"type":"user","name":"gaia-dimming-research"}'}
OBJS = {"Gaia17akq": "2017ayg", "Gaia19apf": "2019ayf", "Gaia19dss": "2019ory",
        "Gaia19cvt": "2019krh", "Gaia18dhi": "2018hyd", "Gaia19axx": "2019bry"}
for alert, tns in OBJS.items():
    url = f"https://www.wis-tns.org/object/{tns}"
    for attempt in range(3):
        try:
            html = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=150).read().decode("utf-8", "replace")
            break
        except Exception as exc:
            html = None
            err = exc
            time.sleep(10)
    if html is None:
        print(f"{alert} AT{tns}: FAIL {err}")
        continue
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    cls = txt.split("Classification Reports", 1)[1][:200] if "Classification Reports" in txt else "(section not found)"
    groups = sorted(set(re.findall(r"(GaiaAlerts|ATLAS|ZTF|Pan-STARRS|ASAS-SN|GOTO|BlackGEM|ePESSTO\+?|PESSTO)", txt)))
    remark = re.search(r"GaiaAlerts ([a-z][^|]{10,120}?) 20\d\dTNSTR", txt)
    bib = re.findall(r"20\d\dTNS[TC]R[\.\d]+[A-Z]", txt)
    print(f"{alert} AT{tns} {url}\n   groups mentioned: {groups}\n   TNS bibcodes: {bib}\n"
          f"   remark: {remark.group(1) if remark else '-'}\n   classification section: {cls}\n")
    time.sleep(5)
print("finished")
