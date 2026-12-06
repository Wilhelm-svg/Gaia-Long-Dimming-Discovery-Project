"""Stage everything git does not ignore and commit, refusing if a secret file would be included.
Usage: .venv\\Scripts\\python.exe tools\\bg.py tools\\commit.py "message" ; result in logs/commit.out"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*a):
    r = subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    print(f"$ git {' '.join(a)}\n{r.stdout[-2000:]}{r.stderr[-2000:]}", flush=True)
    return r


git("add", "-A")
staged = git("diff", "--cached", "--name-only").stdout.split()
bad = [f for f in staged if f == ".env" or f.endswith("/.env") or "token" in f.lower()]
if bad:
    git("reset", "-q")
    sys.exit(f"REFUSED: secret-looking files staged: {bad}")
print(f"{len(staged)} files staged")
git("commit", "-q", "-m", sys.argv[1] if len(sys.argv) > 1 else "update")
git("log", "--oneline", "-n", "3")
print("DONE")
