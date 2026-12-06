"""Show running project jobs and the tail of recent logs, without sleeping.

Usage:  .venv\\Scripts\\python.exe tools\\status.py [lines]
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "logs"


def main(n=4):
    q = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | ForEach-Object { $_.CommandLine }"],
                       capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    for line in q.stdout.splitlines():
        if " -u " in line and "status.py" not in line:
            print("RUNNING", line.split(" -u ", 1)[1].strip())
    for f in sorted(LOGS.glob("*.*"), key=lambda p: p.stat().st_mtime):
        if time.time() - f.stat().st_mtime < 6 * 3600 and f.stat().st_size:
            tail = f.read_text(encoding="utf-8", errors="replace").splitlines()[-n:]
            print(f"--- {f.name}")
            print("\n".join(tail))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
