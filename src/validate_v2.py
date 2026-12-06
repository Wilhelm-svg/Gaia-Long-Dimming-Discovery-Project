"""V2 (trial_log #24): one-shot evaluation of frozen v4 vs v3 on the TEST half of the alert set,
plus the recovery objects. Criterion (2), vetting cost, is evaluated separately from the pixel runs.
"""
import hashlib

import pandas as pd

from tap import RESULTS
from validate_alerts import wilson

ORD = {"LPV", "RR", "CEP", "DSCT|SXPHE", "ECL", "ELL", "RS", "SOLARLIKE", "M", "T2CEP", "ACV"}


def passes(d, skew, long_abbe):
    sig = ((d.g_skew > skew) & (d.g_abbe < 0.65)) | ((d.g_abbe < long_abbe) & (d.g_range > 1.0))
    longev = (d.g_abbe < long_abbe) & (d.g_range > 1.0)
    lpv = d.in_vari_long_period_variable.astype(str).str.lower() == "true"
    cls = ~(d.best_class.isin(ORD) | lpv) | longev
    base = d["n_g>=40"] & (d.g_range > 0.45) & d.ruwe & d["ipd_mp<=5"] & d["G<19.5"] & d.extgal & d.scan_angle_ok
    return (base & sig & cls).astype(bool)


def main():
    d = pd.read_csv(RESULTS / "validation_v1.csv")
    d["half"] = [int(hashlib.md5(n.encode()).hexdigest(), 16) % 2 for n in d.Name]
    t = d[d.half == 1]
    for name, s, la in (("v3", 1.5, 0.05), ("v4", 1.2, 0.15)):
        k, n = int(passes(t, s, la).sum()), len(t)
        lo, hi = wilson(k, n)
        print(f"{name}: test recall {k}/{n} = {k / n:.2f} (95% CI {lo:.2f}-{hi:.2f})")
    r = pd.read_csv(RESULTS / "recovery_test.csv")
    r = r.drop(columns=["ruwe"]).rename(columns={"ruwe<1.4|null": "ruwe", "extgal<0.25": "extgal"})
    r["scan_angle_ok"] = True  # recovery_test does not fetch scan-angle stats; reported as a caveat
    r["in_vari_long_period_variable"] = r["in_vari_long_period_variable"].fillna(False)
    for name, s, la in (("v3", 1.5, 0.05), ("v4", 1.2, 0.15)):
        p = passes(r, s, la)
        print(f"{name} recovery objects passing: {dict(zip(r.name, p))}")
    print("DONE")


if __name__ == "__main__":
    main()
