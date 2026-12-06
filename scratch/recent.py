"""Files modified in the last N minutes under data/ztf, data/rv_epoch, data/cache -> logs/recent.out"""
import datetime
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
mins = float(sys.argv[1]) if len(sys.argv) > 1 else 15
with open(ROOT / "logs" / "recent.out", "w", encoding="utf-8") as o:
    o.write(f"now {datetime.datetime.now():%H:%M:%S}\n")
    for d in ("data/ztf", "data/rv_epoch", "data/cache"):
        fs = [f for f in (ROOT / d).glob("*") if time.time() - f.stat().st_mtime < mins * 60]
        o.write(f"{d}: {len(fs)} files in the last {mins} min\n")
        for f in sorted(fs, key=lambda f: f.stat().st_mtime)[-8:]:
            o.write(f"  {datetime.datetime.fromtimestamp(f.stat().st_mtime):%H:%M:%S} {f.name} {f.stat().st_size}\n")
    o.write("DONE\n")
