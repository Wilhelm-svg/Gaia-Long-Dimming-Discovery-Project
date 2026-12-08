"""Wait until a log file contains a finish marker, then run chain steps.
Default marker: a line equal to DONE. For a multi-step chain whose earlier steps already printed DONE, wait for
the chain's last step instead: --until "=== exit" --count N waits for N such lines.
Usage: .venv\\Scripts\\python.exe tools\\bg.py --log NAME tools\\after.py logs\\job.out [--until TEXT --count N] "src/a.py" ...
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
args = sys.argv[1:]
log = ROOT / args.pop(0)
until, count = None, 1
if args and args[0] == "--until":
    until, args = args[1], args[2:]
if args and args[0] == "--count":
    count, args = int(args[1]), args[2:]


def done():
    if not log.exists():
        return False
    lines = log.read_text(errors="ignore").splitlines()
    if until is None:
        return "DONE" in lines
    return sum(l.startswith(until) for l in lines) >= count


t0 = time.time()
print(f"waiting for {log.name} to finish", flush=True)
while not done():
    time.sleep(30)
    if int(time.time() - t0) % 600 < 30:  # heartbeat, so tools/watch.py does not report a stall
        print(f"  still waiting for {log.name} ({(time.time() - t0) / 60:.0f} min)", flush=True)
print(f"{log.name} finished; running {args}", flush=True)
sys.exit(subprocess.run([sys.executable, "-u", str(ROOT / "tools" / "chain.py"), *args], cwd=ROOT).returncode)
