"""Lead 423817344029845632: ZTF light curve shape and dip colour behaviour."""
import io, sys
from pathlib import Path
import numpy as np, pandas as pd, requests
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

SID, RA, DEC = 423817344029845632, 13.368083, 56.672482
ROOT = Path(__file__).resolve().parents[1]
f = ROOT / "data" / "ztf" / f"{SID}.csv"
f.parent.mkdir(parents=True, exist_ok=True)
if not f.exists():
    r = requests.get("https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves", timeout=400,
                     params={"POS": f"CIRCLE {RA} {DEC} {1.5/3600}", "FORMAT": "csv"})
    r.raise_for_status(); f.write_text(r.text)
df = pd.read_csv(f)
print("rows", len(df), "oids", df.oid.nunique())
df = df[df.catflags == 0]
print("clean rows", len(df))
for b, g in df.groupby("filtercode"):
    m = g.mag
    print(b, len(g), "med %.2f p5 %.2f p95 %.2f max %.2f" % (m.median(), m.quantile(.05), m.quantile(.95), m.max()),
          "mjd %.0f-%.0f" % (g.mjd.min(), g.mjd.max()), "medlim %.2f" % g.limitmag.median())
# Faint-state fraction and dip durations (zr): faint = > med + 0.5
zr = df[df.filtercode == "zr"].sort_values("mjd")
med = zr.mag.median()
faint = zr.mag > med + 0.5
print("zr faint fraction %.3f" % faint.mean())
# group consecutive faint epochs into events (gap > 5 d splits)
ev, cur = [], None
for t, m, fl in zip(zr.mjd, zr.mag, faint):
    if fl:
        if cur and t - cur[1] < 5: cur = [cur[0], t, max(cur[2], m), cur[3] + 1]
        else:
            if cur: ev.append(cur)
            cur = [t, t, m, 1]
    elif cur and t - cur[1] > 5:
        ev.append(cur); cur = None
if cur: ev.append(cur)
print("events (start,end,peakmag,n):", len(ev))
for e in ev[:40]: print("  %.1f %.1f dur %.1f peak %.2f n %d" % (e[0], e[1], e[1]-e[0], e[2], e[3]))
# colour vs depth: pair zg/zr same night
zg = df[df.filtercode == "zg"].copy(); zg["night"] = zg.mjd.round()
zr2 = zr.copy(); zr2["night"] = zr2.mjd.round()
p = zg.groupby("night").mag.median().to_frame("g").join(zr2.groupby("night").mag.median().to_frame("r"), how="inner")
p["dr"] = p.r - p.r.median(); p["dg"] = p.g - p.g.median(); p["gr"] = p.g - p.r
if len(p) > 5:
    slope = np.polyfit(p.dr, p.dg, 1)[0]
    print("paired nights", len(p), "dg/dr slope %.2f (ISM-like dust ~1.4-1.5 for g/r; grey=1)" % slope)
    print(p.sort_values("dr").tail(8).round(2).to_string())
fig, ax = plt.subplots(2, 1, figsize=(11, 7))
for b, c in [("zg", "g"), ("zr", "r"), ("zi", "k")]:
    g = df[df.filtercode == b]; ax[0].plot(g.mjd, g.mag, ".", c=c, ms=3, label=b)
ax[0].invert_yaxis(); ax[0].legend(); ax[0].set_title(f"ZTF {SID}")
if len(p) > 5:
    ax[1].plot(p.dr, p.gr, "o", ms=3); ax[1].set_xlabel("r - median r"); ax[1].set_ylabel("g - r")
fig.savefig(ROOT / "results" / f"ztf_{SID}.png", dpi=90)
print("DONE")
