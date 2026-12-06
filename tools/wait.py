"""Wait up to N seconds, printing a heartbeat every 10 s (keeps the agent shell's output alive), and
stop early when a log file contains a marker. Usage: python tools/wait.py 300 logs/evidence.out DONE"""
import sys
import time
from pathlib import Path

n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
f = Path(sys.argv[2]) if len(sys.argv) > 2 else None
marker = sys.argv[3] if len(sys.argv) > 3 else "DONE"
t0 = time.time()
while time.time() - t0 < n:
    if f and f.exists() and marker in f.read_text(encoding="utf-8", errors="ignore"):
        print(f"marker found after {time.time() - t0:.0f}s")
        break
    time.sleep(10)
    print(f".{time.time() - t0:.0f}", end=" ", flush=True)
print("\nwaited", round(time.time() - t0), "s")
