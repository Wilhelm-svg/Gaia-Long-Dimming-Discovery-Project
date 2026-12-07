"""#46d follow-up: in the controls, g and r often peak one daily alias apart (61.84 vs 60.84 /d; 41.68 vs
40.68 /d): the signal is found in both bands but on different aliases. Test an alias-tolerant agreement rule
(|f_g - f_r - k * 1.0027| < 0.1% for k = -2..2) on the SAME injection-recovery data first (null FP must stay
<= 0.05), then apply it to controls and candidates. Peaks within 1.5 /d of the 19.2 /d search edge are flagged."""
import numpy as np
import pandas as pd

SID = 1.0027379


def agree(a, b, alias):
    ks = range(-2, 3) if alias else [0]
    return np.any([np.abs(a - b - k * SID) < 0.001 * np.maximum(a, b) for k in ks], axis=0)


r = pd.read_csv("results/blap_inject_2band.csv")
both = r.null_zg.notna() & r.null_zr.notna()
for alias in (False, True):
    fp = agree(r.null_zg, r.null_zr, alias)[both].mean()
    inj = agree(r.inj_zg, r.inj_zr, alias) & (agree(r.inj_zg, r.inj_f, alias) | agree(r.inj_zr, r.inj_f, alias))
    rec = inj[both & (r.n > 300)].mean()
    print(f"alias-tolerant={alias}: null FP {fp:.3f}, recovery (n > 300) {rec:.2f}")
b = pd.read_csv("results/blap_2band.csv")
ok = b.ztf == "OK"
b["det_exact"] = ok & agree(b.f_zg, b.f_zr, False)
b["det_alias"] = ok & agree(b.f_zg, b.f_zr, True)
b["edge"] = np.minimum(b.f_zg, b.f_zr) < 19.2 + 1.5
print(b[ok].groupby("role")[["det_exact", "det_alias"]].agg(["sum", "count"]).to_string())
pd.set_option("display.width", 200)
c = b[ok & (b.role == "candidate") & b.det_alias]
print(c[["source_id", "gmag", "frequency", "f_zg", "f_zr", "p_min", "amp_zr", "det_exact", "edge"]].round(3).to_string(index=False))
b.to_csv("results/blap_2band_alias.csv", index=False)
print("DONE")
