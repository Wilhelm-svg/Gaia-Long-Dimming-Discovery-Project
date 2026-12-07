"""Project recap numbers from files on disk (no recollection): data volumes, light curves, candidates."""
import glob
import os
from pathlib import Path
import pandas as pd

R = Path("results")
D = Path("data")
out = []


def n(pattern):
    return len(glob.glob(pattern))


def size(pattern):
    return sum(os.path.getsize(f) for f in glob.glob(pattern, recursive=True)) / 1e9


out.append(("Gaia DR4 G-band light curves (bulk CDN)", n("data/lc_g/*.parquet")))
out.append(("Gaia DR4 full-colour light curves", n("data/lc/*.parquet")))
out.append(("Gaia DR4 epoch-RV series", n("data/rv_epoch/*.parquet")))
out.append(("Gaia alert light curves (cached)", n("data/alert_lc/*")))
out.append(("ZTF light curves", n("data/ztf/*.csv")))
out.append(("ATLAS forced-photometry files", n("data/atlas/*")))
out.append(("NEOWISE caches", n("data/cache/neowise2_*")))
out.append(("GALEX lookups", n("data/cache/galex/*")))
out.append(("VizieR cones", n("data/cache/vizier/*")))
out.append(("cached TAP results", n("data/cache/*.parquet")))
out.append(("bulk-scan result files", n("data/cache/scan_*/*.parquet")))
out.append(("data on disk (GB)", round(size("data/**/*"), 2)))
for f, label in [("rv_anomalies.csv", "RV-variable stars screened (G_RVS<=12, cuts)"), ("v5_vari_summary_hits.csv", "v5 dimming hits all-sky"),
                 ("rare_dr4_unique.csv", "rare-class sources (non-WD)"), ("fgk_dimmers.csv", "FGK-dwarf v5 hits"),
                 ("rd_dimmers.csv", "red-dwarf v5 hits"), ("dr4_alerts_map.csv", "alerts mapped to DR4"),
                 ("sdb_new_candidates.csv", "new hot-subdwarf candidates"), ("rv_sync.csv", "new SB1 candidates")]:
    try:
        out.append((label, len(pd.read_csv(R / f, usecols=[0]))))
    except Exception as e:
        out.append((label, f"n/a ({str(e)[:30]})"))
c = pd.read_csv(R / "candidates.csv")
out.append(("dimming pool", len(c)))
for t, k in c.tier.value_counts().items():
    out.append((f"  tier {t}", k))
tl = Path("docs/trial_log.md").read_text(encoding="utf-8").splitlines()
out.append(("trial-log rows", sum(1 for l in tl if l.startswith("| ") and l[2:3].isdigit())))
code = sum(sum(1 for _ in open(f, encoding="utf-8", errors="ignore")) for f in glob.glob("src/*.py") + glob.glob("tests/*.py") + glob.glob("tools/*.py"))
scr = sum(sum(1 for _ in open(f, encoding="utf-8", errors="ignore")) for f in glob.glob("scratch/*.py"))
out.append(("lines of code src+tests+tools", code))
out.append(("lines of code scratch", scr))
out.append(("src modules", n("src/*.py")))
with open("logs/recap.out", "w", encoding="utf-8") as o:
    for k, v in out:
        o.write(f"{k}: {v}\n")
    o.write("DONE\n")
