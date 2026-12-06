import sys
import pandas as pd
sys.path.insert(0, "src")
from alert_census import FADE, extragalactic

a = pd.read_csv("data/gaia_alerts_index.csv")
a["Date"] = pd.to_datetime(a.Date, errors="coerce")
com, cls = a.Comment.fillna(""), a.Class.fillna("")
stellar = ~extragalactic(com) & ~extragalactic(cls)
fade = com.str.contains(FADE, case=False, regex=True)
RISE = r"\brise|\brising|\bbrighten|\brecover|\breturn"
rise = com.str.contains(RISE, case=False, regex=True)
dm = a.AlertMag - a.HistoricMag
win = (a.Date >= "2014-07-25") & (a.Date <= "2020-01-20")
print("all alerts", len(a), "stellar", int(stellar.sum()))
print("stellar fade, dmag>=0.5: in window", int((stellar & fade & (dm >= 0.5) & win).sum()),
      " after window", int((stellar & fade & (dm >= 0.5) & ~win).sum()))
print("stellar rise comment, dmag<=-1 (brightening):", int((stellar & rise & (dm <= -1)).sum()))
print("stellar rise comment, dmag<=-1, Class unknown:", int((stellar & rise & (dm <= -1) & (cls == "unknown")).sum()))
for n in ["Gaia17bpp", "Gaia21bcv", "Gaia20ehk"]:
    r = a[a.Name == n].index[0]
    print(n, "stellar", bool(stellar[r]), "fade", bool(fade[r]), "rise", bool(rise[r]), "dmag", round(dm[r], 2))
print("DONE")
