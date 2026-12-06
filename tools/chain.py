"""Run several pipeline steps in order, stopping at the first failure (one detached job instead of
several hand-launched ones). Each step is a quoted command line of python arguments.
Usage: .venv\\Scripts\\python.exe tools\\bg.py --log NAME tools\\chain.py "src/a.py x" "src/b.py"
"""
import shlex
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

for step in sys.argv[1:]:
    t0 = time.time()
    print(f"=== {step}", flush=True)
    r = subprocess.run([sys.executable, "-u", *shlex.split(step)], cwd=ROOT)
    print(f"=== exit {r.returncode} after {time.time() - t0:.0f}s", flush=True)
    if r.returncode:
        sys.exit(r.returncode)
print("DONE")
