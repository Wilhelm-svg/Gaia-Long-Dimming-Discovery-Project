"""Run a script fully detached from the calling console, logging to logs/<name>.out/.err.

Usage:  .venv\\Scripts\\python.exe tools\\bg.py scratch\\x.py [args...]
Why: child processes attached to the agent's interactive console (Start-Process -NoNewWindow, and
some redirected launches) wedged it repeatedly on 2026-12-06/07. DETACHED_PROCESS gives the job no
console at all, so it cannot hold the caller's console handles; the caller returns immediately.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / "logs"


def main(argv):
    if not argv:
        sys.exit(__doc__)
    LOGS.mkdir(exist_ok=True)
    name = None
    if argv[0] == "--log":  # --log NAME: separate logs for two runs of the same script
        name, argv = argv[1], argv[2:]
    name = name or Path(argv[1] if argv[0] == "-m" and len(argv) > 1 else argv[0]).stem
    out, err = open(LOGS / f"{name}.out", "w"), open(LOGS / f"{name}.err", "w")
    flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    # UTF-8 output: a paper title with a star symbol crashed a job under Windows' cp1252 (2026-12-07)
    env = {**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}
    # NOTE (2026-12-09): stderr (tracebacks) goes to <name>.err, not .out. Reading only .out hid crashes for hours.
    p = subprocess.Popen([sys.executable, "-u", *argv], cwd=ROOT, stdout=out, stderr=err, env=env,
                         stdin=subprocess.DEVNULL, creationflags=flags, close_fds=True)
    # pid file for tools/watch.py: lets the watcher tell "still running" from "died silently"
    (LOGS / f"{name}.pid").write_text(f"{p.pid} {__import__('time').time():.0f} {' '.join(argv)}")
    print(f"started {name} pid {p.pid} -> logs\\{name}.out (errors: logs\\{name}.err)")


if __name__ == "__main__":
    main(sys.argv[1:])
