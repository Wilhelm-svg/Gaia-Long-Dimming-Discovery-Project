"""Count dimming-related topic keywords in each DR4 full text in scratch/dr4_fulltext/ (outside nothing:
reference lists are included, so counts are an upper bound on attention).
Usage: python scratch/topic_matrix.py > scratch/topic_matrix_out.txt"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOPICS = {
    "dip": r"\bdipper|\bdips?\b|dipping",
    "dim": r"dimming",
    "fade": r"\bfad(e|es|ed|ing)\b",
    "alert": r"science alerts?|Gaia alerts?|science_alerts",
    "rcb": r"R Cor(onae)? Bor|\bRCB\b|R CrB",
    "vyscl": r"VY Scl|low state",
    "symb": r"symbiotic",
    "occ": r"occult|disk eclipse|disc eclipse|eclipsing dis[ck]",
    "aper": r"aperiodic|long[- ]timescale|long[- ]term trend",
    "vsum": r"vari_summary",
    "vuns": r"vari_unsupervised|latent space",
}
rows = []
for f in sorted((ROOT / "scratch" / "dr4_fulltext").iterdir()):
    txt = f.read_text(encoding="utf-8", errors="replace")
    c = {k: len(re.findall(p, txt, re.I)) for k, p in TOPICS.items()}
    rows.append((f.stem, c))
print("paper".ljust(28) + "".join(k.rjust(7) for k in TOPICS))
for name, c in rows:
    if sum(c.values()):
        print(name[:28].ljust(28) + "".join(str(c[k]).rjust(7) for k in TOPICS))
