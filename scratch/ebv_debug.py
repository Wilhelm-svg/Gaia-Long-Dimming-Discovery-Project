import re, sys
sys.path.insert(0, "src")
import pandas as pd, requests
a = pd.read_csv("results/ap_check.csv")
c = a[(a.cls == "SDB") & (a.role == "control")].sample(200, random_state=1)
r0 = c.iloc[0]
print(r0.ra, r0.dec)
r = requests.get("https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust",
                 params={"locstr": f"{r0.ra} {r0.dec} equ j2000", "regSize": "2.0"}, timeout=120)
print(r.status_code, r.text[:1500])
print("DONE")
