"""Download full text (arXiv HTML, falling back to ar5iv, then PDF via pypdf if installed) for a list of
papers and grep for the six target alert names, TNS names and Gaia source ids. Also greps the local
scratch/dr4_fulltext/ corpus. Usage: python -u scratch/grep_fulltext.py > scratch/grep_fulltext_out.txt"""
import io
import re
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "scratch" / "fulltext_update"
CACHE.mkdir(exist_ok=True)
UA = {"User-Agent": "gaia-dimming-research/0.1"}
PATTERNS = [
    r"Gaia\s?17akq", r"Gaia\s?19apf", r"Gaia\s?19dss", r"Gaia\s?19cvt", r"Gaia\s?18dhi", r"Gaia\s?19axx",
    r"2017ayg", r"2019ayf", r"2019ory", r"2019krh", r"2018hyd", r"2019bry",
    "5959498364248569088", "6129723521808742656", "4268452092069152000",
    "5858401671681943552", "5862467184652460032", "4118887075850945280",
]
PAPERS = """2601.10404 1904.04068 1905.03063 2106.01394 2210.01431 2005.09911 2010.16337 2601.14932 2411.09566
2503.23530 2601.16826 2611.24561 2508.03964 2603.10952 2612.01006 2307.01629 2103.10313 2207.02341 1601.02827
2611.14723 2505.02227 2212.03919 2009.14709 2309.10148 2309.10139 2112.07693 2610.37404 2608.21923""".split()


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
        return r.read()


def text_of(aid):
    f = CACHE / f"{aid}.txt"
    if f.exists():
        return f.read_text(encoding="utf-8"), "cache"
    for url in (f"https://arxiv.org/html/{aid}", f"https://ar5iv.labs.arxiv.org/html/{aid}"):
        try:
            raw = get(url).decode("utf-8", "replace")
            if len(raw) > 20000:
                txt = re.sub(r"<[^>]+>", " ", raw)
                f.write_text(txt, encoding="utf-8")
                return txt, url
        except Exception:
            pass
        time.sleep(2)
    try:
        from pypdf import PdfReader
        pdf = PdfReader(io.BytesIO(get(f"https://arxiv.org/pdf/{aid}")))
        txt = "\n".join(p.extract_text() or "" for p in pdf.pages)
        f.write_text(txt, encoding="utf-8")
        return txt, "pdf"
    except Exception as exc:
        return "", f"FAIL {exc}"


for aid in PAPERS:
    txt, src = text_of(aid)
    hits = {p: len(re.findall(p, txt)) for p in PATTERNS}
    hits = {k: v for k, v in hits.items() if v}
    n_alert = len(re.findall(r"Gaia\s?\d\d[a-z]{3}", txt))
    print(f"{aid} chars={len(txt):7d} src={src[:40]:40s} distinct-alert-names={len(set(re.findall(r'Gaia ?\d\d[a-z]{3}', txt)))} hits={hits}")
    time.sleep(1)

local = ROOT / "scratch" / "dr4_fulltext"
if local.exists():
    for f in sorted(local.iterdir()):
        try:
            txt = f.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        hits = {p: len(re.findall(p, txt)) for p in PATTERNS}
        hits = {k: v for k, v in hits.items() if v}
        if hits:
            print("LOCAL", f.name, hits)
    print("local corpus files:", len(list(local.iterdir())))
print("finished")
