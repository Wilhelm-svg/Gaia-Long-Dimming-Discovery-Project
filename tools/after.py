"""Wait until a log file contains a line equal to DONE (a finished bg job), then run chain steps.
Usage: .venv\\Scripts\\python.exe tools\\bg.py --log NAME tools\\after.py logs\\job.out "src/a.py" "src/b.py"
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
log = ROOT / sys.argv[1]
while not (log.exists() and "DONE" in log.read_text(errors="ignore").splitlines()):
    time.sleep(30)
print(f"{log.name} finished; running {sys.argv[2:]}", flush=True)
sys.exit(subprocess.run([sys.executable, "-u", str(ROOT / "tools" / "chain.py"), *sys.argv[2:]], cwd=ROOT).returncode)
