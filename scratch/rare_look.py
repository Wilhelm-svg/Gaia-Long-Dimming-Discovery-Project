"""#48 R1 diagnostics (distributions per class; no individual star judged): de-duplicated counts (the
SIMBAD merge in blap_channel multiplied duplicate source_ids), and for the not-in-SIMBAD rows: G, BP-RP,
|b|, parallax S/N, absolute G, and LMC/SMC membership by position."""
import numpy as np
import pandas as pd

d = pd.read_csv("results/rare_dr4.csv", dtype={"source_id": "int64"})
n0 = len(d)
d = d.drop_duplicates("source_id")
print(f"rows {n0} -> {len(d)} unique sources")
d["new"] = d.simbad_id.isna()
lmc = np.hypot((d.ra - 80.9) * np.cos(np.radians(-69.75)), d.dec + 69.75) < 8
smc = np.hypot((d.ra - 13.2) * np.cos(np.radians(-72.8)), d.dec + 72.8) < 4
d["mc"] = lmc | smc
print(pd.crosstab(d.cls, d.new, margins=True).to_string())
for c in ["WR", "SDB", "RCB", "BLAP", "ACYG"]:
    s = d[(d.cls == c) & d.new]
    if not len(s):
        continue
    print(f"\n{c} not in SIMBAD: {len(s)}; in LMC/SMC {int(s.mc.sum())}; p_class > 0.8: {int((s.p_class > 0.8).sum())}")
    print("  G:", s.gmag.quantile([.05, .5, .95]).round(2).to_dict(), " BP-RP:", s.bp_rp.quantile([.05, .5, .95]).round(2).to_dict())
    print("  |b|:", pd.cut(s.b.abs(), [0, 2, 5, 10, 30, 90]).value_counts().sort_index().to_dict())
    good = s[s.plx_snr > 5]
    absg = good.gmag + 5 * np.log10(good.parallax / 100)
    print(f"  plx S/N > 5: {len(good)}; M_G quantiles {absg.quantile([.05, .5, .95]).round(2).to_dict() if len(good) else {}}")
    print("  RUWE > 1.4:", int((s.ruwe > 1.4).sum()), " ipd_mp > 5:", int((s.ipd_mp > 5).sum()))
    k = d[(d.cls == c) & ~d.new]
    print(f"  known ones: SIMBAD types {k.simbad_otype.value_counts().head(5).to_dict()}; BP-RP median {k.bp_rp.median():.2f}; "
          f"LMC/SMC {int(k.mc.sum())} of {len(k)}")
d.to_csv("results/rare_dr4_unique.csv", index=False)
print("DONE")
