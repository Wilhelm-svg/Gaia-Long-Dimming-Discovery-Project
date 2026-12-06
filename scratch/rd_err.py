"""Show the full TAP error for the rd_dimmers chunk query."""
import sys
sys.path.insert(0, "src")
import tap
from rd_dimmers import ADQL, POP, SPAN1

q = ADQL.format(lo=0, hi=SPAN1 - 1, skew=1.2, abbe=0.65, rng=0.45) + POP
for svc in tap.GAIA_MIRRORS:
    try:
        print(svc, len(tap._run_async(svc, q, 600)))
    except Exception as e:
        print(svc, "ERROR:", str(e)[-700:])
print("DONE")
