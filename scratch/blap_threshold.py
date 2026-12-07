"""#46c v2 decision: pick the detection threshold from the injection-recovery results (results/blap_inject.csv)
with the rule fixed in #46c: the smallest Lomb-Scargle power threshold whose null false-positive rate is
<= 0.05, accepted only if recovery for light curves with n > 300 is >= 0.6. Then re-run the ZTF period search
(v2 detrending + alias mask; light curves are cached) on the DR4 BLAP-class candidates and apply it."""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd

r = pd.read_csv("results/blap_inject.csv")
rows = []
for thr in np.arange(0.10, 0.36, 0.02):
    fp = (r.null_power > thr).mean()
    rec = (r.recovered & (r.rec_power > thr))
    rows.append({"thr": round(thr, 2), "null_fp": round(fp, 3), "rec_all": round(rec.mean(), 2),
                 "rec_n300": round(rec[r.n > 300].mean(), 2)})
t = pd.DataFrame(rows)
print(t.to_string(index=False))
ok = t[(t.null_fp <= 0.05) & (t.rec_n300 >= 0.6)]
if ok.empty:
    print("NO threshold meets null FP <= 0.05 with recovery >= 0.6 (n > 300): ZTF test not usable")
    print("DONE")
    sys.exit()
thr = float(ok.thr.min())
print(f"chosen power threshold {thr}")
import blap_ztf
blap_ztf.main(False, 200)
z = pd.read_csv("results/blap_ztf.csv", dtype={"source_id": "int64"})
z["detected"] = (z.ztf == "OK") & (z.power > thr) & (z.n_ztf > 300)
z["p_ok"] = z.p_ztf_min.between(10, 75)
pd.set_option("display.width", 220)
print(z[["source_id", "gmag", "frequency", "f_ztf", "p_ztf_min", "power", "amp_ztf", "n_ztf", "sts_match", "detected"]]
      .round(3).to_string(index=False))
print(f"detected above threshold with n > 300: {int(z.detected.sum())} of {int((z.ztf == 'OK').sum())} with ZTF data")
z.to_csv("results/blap_ztf_v2.csv", index=False)
print("DONE")
