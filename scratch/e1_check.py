"""Trial #34 E1: the frozen evidence rules on the four hand-confirmed (lead, survey) pairs."""
import sys
sys.path.insert(0, "src")
import evidence

pool = evidence.load_pool()
pairs = [("Gaia19dpn", "skymapper"), ("Gaia20emj", "ztf"), ("Gaia19dss", "ztf"), ("Gaia19bis", "skymapper"),
         ("Gaia19dpn", "neowise"), ("Gaia20emj", "neowise")]
hits = 0
for name, s in pairs:
    r = next(pool[pool.Name == name].itertuples())
    fn, _, mf, fl = evidence.SURVEYS[s]
    row, null = evidence.survey_row(r, s, fn, mf, fl)
    ok = row[s] == "CONFIRMS"
    hits += ok if pairs.index((name, s)) < 4 else 0
    print(f"{name:10s} {s:9s} window MJD {r.w0:.0f}-{r.w1:.0f}: {row}")
print(f"E1: {hits}/4 pre-registered pairs CONFIRMS -> {'PASS' if hits >= 3 else 'FAIL'}")
print("DONE")
