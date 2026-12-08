"""Health check for background jobs started with tools/bg.py. One line per job:

  RUNNING   alive and the log moved in the last STALE minutes (shows the latest progress/ETA line)
  STALLED   alive but the log has not moved for > STALE minutes (stuck on a network call, or a silent loop)
  CRASHED   process gone without "DONE", a non-zero "=== exit", or a Traceback in the .err log
  DONE      finished normally
Warnings: number of ERROR/FAILED lines in the .out log (a job can run "fine" while every query fails).

Usage: .venv\\Scripts\\python.exe tools\\watch.py [stale_minutes] [--all]   (shortcut: .\\st)
Exit code 1 if any job is CRASHED or STALLED, so it can be scripted.
"""
import ctypes
import re
import sys
import time
from pathlib import Path

LOGS = Path(__file__).resolve().parent.parent / "logs"
STALE = float(next((a for a in sys.argv[1:] if a.replace(".", "").isdigit()), 15))
SHOW_ALL = "--all" in sys.argv


def alive(pid):
    """True if a Windows process with this pid is still running (OpenProcess + GetExitCodeProcess)."""
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return False
    code = ctypes.c_ulong()
    ok = k.GetExitCodeProcess(h, ctypes.byref(code))
    k.CloseHandle(h)
    return bool(ok) and code.value == 259  # STILL_ACTIVE


def tail(f, n=400):
    if not f.exists():
        return []
    return f.read_text(encoding="utf-8", errors="replace").splitlines()[-n:]


def main():
    bad = 0
    now = time.time()
    rows = []
    for pf in sorted(LOGS.glob("*.pid"), key=lambda p: p.stat().st_mtime):
        name = pf.stem
        pid, t0, cmd = pf.read_text().split(" ", 2)
        out, err = LOGS / f"{name}.out", LOGS / f"{name}.err"
        lo, le = tail(out), tail(err, 60)
        age = (now - out.stat().st_mtime) / 60 if out.exists() else float("inf")
        run = alive(int(pid))
        exits = [l for l in lo if l.startswith("=== exit ")]
        nonzero = [l for l in exits if not l.startswith("=== exit 0 ")]
        tb = any(l.startswith("Traceback") for l in le)
        done = bool(lo) and lo[-1].strip() == "DONE" and not nonzero
        if done:  # a finished log wins: Windows reuses PIDs, so "alive" can be a different process
            state = "DONE"
        elif run and age > STALE:
            state = "STALLED"
        elif run:
            state = "RUNNING"
        else:
            state = "CRASHED"
        if run and (tb or nonzero):
            state = "CRASHED"  # a chain step failed; the chain itself is exiting
        if state == "DONE" and not SHOW_ALL and now - float(t0) > 12 * 3600:
            continue
        warn = sum(bool(re.search(r"\bERROR\b|FAILED", l)) for l in lo)
        prog = next((l.strip() for l in reversed(lo) if re.search(r"ETA|\d+/\d+", l)), "")
        last = lo[-1].strip() if lo else "(empty log)"
        why = ""
        if state == "CRASHED":
            why = next((l.strip() for l in reversed(le) if l.strip() and not l.startswith(" ")), "") or (nonzero[-1] if nonzero else "process gone, no DONE")
        bad += state in ("CRASHED", "STALLED")
        rows.append((state, name, age, (now - float(t0)) / 60, warn, prog or last, why))
    order = {"CRASHED": 0, "STALLED": 1, "RUNNING": 2, "DONE": 3}
    for state, name, age, el, warn, info, why in sorted(rows, key=lambda r: order[r[0]]):
        print(f"{state:8} {name:10} log {age:5.1f} min ago | running {el:6.0f} min | warnings {warn:3} | {info[:90]}")
        if why:
            print(f"{'':8} -> {why[:140]}")
    if not rows:
        print("no jobs started with tools/bg.py in the last 12 h (use --all for older ones)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
