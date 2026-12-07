"""Positive controls for src/vizier.py: each must return >= 1 row (else the client, not the sky, is wrong)."""
import sys
sys.path.insert(0, "src")
import vizier

CASES = [("I/239/hip_main", 279.23473, 38.78369, "Vega in Hipparcos"),
         ("B/sb9", 79.17233, 45.99799, "Capella in SB9"),
         ("III/286", 279.23473, 38.78369, "Vega in APOGEE DR17 (may be absent: too bright)"),
         ("J/A+A/662/A40", 146.97, 34.50, "random position in Culpan+2022 (expect 0)")]
for src, ra, dec, label in CASES:
    try:
        d = vizier.cone(src, ra, dec, 10.0)
        print(f"{label}: {len(d)} rows; columns {list(d.columns)[:8]}")
    except Exception as e:
        print(f"{label}: ERROR {e}")
f = sorted(vizier.DIR.glob("*.tsv"), key=lambda p: p.stat().st_mtime)[-1]
print("--- raw sample of the last response ---")
print("\n".join(f.read_text(encoding="utf-8").splitlines()[:40]))
print("DONE")
