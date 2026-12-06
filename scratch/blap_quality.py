"""#46a design data: quality columns (RUWE, IPD multi-peak, DR4 spurious-signal scan-angle significances) for
the 41 BLAP controls kept by the #46 rule, and the same columns' distribution in one complete hit chunk."""
import sys
sys.path.insert(0, "src")
import numpy as np
import pandas as pd
from dimming import scan_angle_flag
from tap import query, CACHE

c = pd.read_csv("results/blap_controls.csv")
c = c[(c.frequency > 25) & (c.amp > 0.14) & (c.nfov >= 40)]
ids = ",".join(str(int(x)) for x in c.source_id)
q = f"""SELECT g.source_id, g.phot_g_mean_mag AS gmag, g.ruwe, g.ipd_frac_multi_peak AS ipd_mp, g.phot_variable_best_class AS vclass,
  s.phot_g_scanangle_sig24 AS sig24, s.astro_scanangle_sig35 AS sig35
  FROM gaiadr4.gaia_source AS g LEFT OUTER JOIN gaiadr4.spurious_signal AS s ON s.source_id = g.source_id
  WHERE g.source_id IN ({ids})"""
k = query(q, name="blap46a_quality")
k["spurious"] = scan_angle_flag(k)
print(k.drop(columns=["source_id"]).round(2).to_string(index=False))
print(f"controls: {len(k)}; ruwe > 1.4: {(k.ruwe > 1.4).sum()}; ruwe null: {k.ruwe.isna().sum()}; ipd_mp > 2: {(k.ipd_mp > 2).sum()}; "
      f"scan-angle spurious: {k.spurious.sum()}; vclass: {k.vclass.fillna('NONE').value_counts().to_dict()}")
h = pd.read_parquet(CACHE / "sts46_hpx0_2.parquet")
ids = h.source_id.sample(min(len(h), 3000), random_state=1).astype(int).astype(str)
q = f"""SELECT source_id, phot_g_scanangle_sig24 AS sig24, astro_scanangle_sig35 AS sig35 FROM gaiadr4.spurious_signal
  WHERE source_id IN ({','.join(ids)})"""
s = query(q, name="sts46a_spur_sample", timeout=600)
m = h.merge(s, on="source_id", how="inner")
m["spurious"] = scan_angle_flag(m)
print(f"hit sample with a spurious_signal row: {len(m)} of {len(ids)}; flagged spurious: {m.spurious.mean():.3f}")
ok = (m.ruwe.isna() | (m.ruwe < 1.4)) & (m.ipd_mp <= 2) & ~m.spurious & m.amp.between(0.14, 0.5) & \
     ~(m.frequency.sub(67.8).abs() < 1.5)
print(f"hit sample passing all quality cuts: {ok.mean():.3f}")
print("DONE")
