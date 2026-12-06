"""Status snapshot -> logs/status.out: time, running python jobs, log sizes and tails."""
import datetime
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGS = ["rv44c_run", "fgk47", "blap_ctrl", "chain_atlas"]
with open(ROOT / "logs" / "status.out", "w", encoding="utf-8") as o:
    o.write(f"now {datetime.datetime.now().isoformat(timespec='seconds')}\n")
    ps = subprocess.run(["powershell", "-NoProfile", "-Command",
                         "Get-CimInstance Win32_Process -Filter \"name='python.exe'\" | ForEach-Object { \"$($_.ProcessId) $($_.CommandLine)\" }"],
                        capture_output=True, text=True).stdout
    o.write("".join(f"  {l[-120:]}\n" for l in ps.splitlines() if ".venv" in l and "status.py" not in l))
    for n in LOGS:
        for ext in ("out", "err"):
            f = ROOT / "logs" / f"{n}.{ext}"
            if f.exists():
                t = f.read_text(encoding="utf-8", errors="replace").splitlines()
                mt = datetime.datetime.fromtimestamp(f.stat().st_mtime).strftime("%H:%M:%S")
                o.write(f"--- {n}.{ext} ({len(t)} lines, {mt})\n" + "".join(f"  {l[:200]}\n" for l in t[-4:]))
    o.write("DONE\n")
