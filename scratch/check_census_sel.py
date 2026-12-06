import re
import sys
import pandas as pd
sys.path.insert(0, "src")
from alert_census import FADE, EXTRAGAL, DR4_START, DR4_END

a = pd.read_csv("data/gaia_alerts_index.csv")
a["Date"] = pd.to_datetime(a["Date"], errors="coerce")
com, cls = a.Comment.fillna(""), a.Class.fillna("")
base = (a.Date >= DR4_START) & (a.Date <= DR4_END) & com.str.contains(FADE, case=False, regex=True) & (a.AlertMag - a.HistoricMag >= 0.5)
print("base:", base.sum())
cx = cls.str.contains(EXTRAGAL, case=False, regex=True)
mx = com.str.contains(EXTRAGAL, case=False, regex=True)
print("dropped by class:", (base & cx).sum(), " by comment only:", (base & mx & ~cx).sum())
d = a[base & mx & ~cx]
pat = re.compile(EXTRAGAL, re.I)
d = d.assign(hit=d.Comment.map(lambda s: pat.search(s).group(0)))
print(d.hit.value_counts().to_string())
with pd.option_context("display.width", 250, "display.max_colwidth", 110):
    print(d[["Name", "Class", "hit", "Comment"]].to_string(index=False))
print("DONE")
