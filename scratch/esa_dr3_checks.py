"""ESA Gaia TAP answered again (service matrix 2026-12-07 17:00): fetch the DR3 tables ARI lacks.
(a) DR3 ESP-ELS labels of the 8 WR candidates (#51d could not do this); (b) DR3 vari_compact_companion
membership of the #53 stars (cc_vet printed ERROR for it)."""
import sys
sys.path.insert(0, "src")
import pandas as pd
from tap import GAIA_TAP, query

w = pd.read_csv("results/wrcat_match.csv", dtype={"source_id": "int64"})
ids = w[(w.role == "candidate") & w.wr_els & ~w.match].source_id.tolist()
a = query("SELECT source_id, classlabel_espels, classprob_espels_wcstar, classprob_espels_wnstar, classprob_espels_bestar, "
          f"classprob_espels_pne FROM gaiadr3.astrophysical_parameters WHERE source_id IN ({','.join(map(str, ids))})",
          name="wr51e_dr3_espels", service=GAIA_TAP)
pd.set_option("display.width", 200)
print("DR3 ESP-ELS for the 8 WR candidates:")
print(a.round(3).to_string(index=False))
c = pd.read_csv("results/cc_rv.csv", dtype={"source_id": "int64"})
b = query(f"SELECT source_id, period, mod_min_mass_ratio FROM gaiadr3.vari_compact_companion WHERE source_id IN "
          f"({','.join(map(str, c.source_id))})", name="cc53_dr3", service=GAIA_TAP)
print(f"\n#53 stars in DR3 vari_compact_companion: {len(b)} of {len(c)}")
print("3401898906303342848 in DR3 list:", 3401898906303342848 in set(b.source_id))
print("DONE")
